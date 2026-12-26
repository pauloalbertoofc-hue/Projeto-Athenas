"""Dense feed-forward networks and explicit backpropagation in Python.

Convention: vectors are columns, W has shape (output_size, input_size).
Network loss is the mean scalar loss across outputs and across examples.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import fsum, sqrt
from random import Random
from typing import Iterable

from .activations import Activation
from .losses import Loss
from .numerics import Matrix, ShapeError, Vector, _dimension, _result
from .training import TrainingConfig


@dataclass(frozen=True, slots=True)
class LayerTrace:
    inputs: Vector
    preactivation: Vector
    output: Vector


@dataclass(frozen=True, slots=True)
class DenseLayer:
    weights: Matrix
    biases: Vector
    activation: Activation

    def __post_init__(self) -> None:
        if not isinstance(self.weights, Matrix) or not isinstance(self.biases, Vector):
            raise TypeError("Expected Matrix weights and Vector biases")
        if not isinstance(self.activation, Activation):
            raise TypeError("activation must be an Activation")
        if self.weights.shape[0] != self.biases.size:
            raise ShapeError("Bias count differs from the number of output neurons")

    @property
    def input_size(self) -> int:
        return self.weights.shape[1]

    @property
    def output_size(self) -> int:
        return self.weights.shape[0]

    def evaluate(self, inputs: Vector) -> LayerTrace:
        z = self.weights.matvec(inputs).add(self.biases)
        return LayerTrace(inputs, z, Vector(self.activation(v) for v in z.values))

    def forward(self, inputs: Vector) -> Vector:
        return self.evaluate(inputs).output


@dataclass(frozen=True, slots=True, init=False)
class DenseNetwork:
    layers: tuple[DenseLayer, ...]

    def __init__(self, layers: Iterable[DenseLayer]) -> None:
        data = tuple(layers)
        if not data:
            raise ShapeError("A network requires at least one layer")
        if any(not isinstance(layer, DenseLayer) for layer in data):
            raise TypeError("All layers must be DenseLayer objects")
        for previous, following in zip(data, data[1:]):
            if previous.output_size != following.input_size:
                raise ShapeError("Adjacent layer dimensions are incompatible")
        object.__setattr__(self, "layers", data)

    @property
    def input_size(self) -> int:
        return self.layers[0].input_size

    @property
    def output_size(self) -> int:
        return self.layers[-1].output_size

    @classmethod
    def initialized(cls, sizes: Iterable[int], activations: Iterable[Activation],
                    *, seed: int) -> DenseNetwork:
        """Seeded Glorot uniform (He uniform for ReLU); biases start at zero."""
        dims = tuple(_dimension(size) for size in sizes)
        acts = tuple(activations)
        if len(dims) < 2 or len(acts) != len(dims)-1:
            raise ShapeError("Provide one activation for each pair of dimensions")
        if any(not isinstance(act, Activation) for act in acts):
            raise TypeError("Expected Activation objects")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an integer")
        rng = Random(seed)
        layers = []
        for fan_in, fan_out, activation in zip(dims, dims[1:], acts):
            bound = (sqrt(6.0/fan_in) if activation is Activation.RELU
                     else sqrt(6.0/(fan_in+fan_out)))
            weights = Matrix(
                [rng.uniform(-bound, bound) for _ in range(fan_in)]
                for _ in range(fan_out)
            )
            layers.append(DenseLayer(weights, Vector.zeros(fan_out), activation))
        return cls(layers)

    def evaluate(self, inputs: Vector) -> tuple[LayerTrace, ...]:
        traces = []
        state = inputs
        for layer in self.layers:
            trace = layer.evaluate(state)
            traces.append(trace)
            state = trace.output
        return tuple(traces)

    def forward(self, inputs: Vector) -> Vector:
        return self.evaluate(inputs)[-1].output


@dataclass(frozen=True, slots=True)
class NetworkExample:
    inputs: Vector
    targets: Vector

    def __post_init__(self) -> None:
        if not isinstance(self.inputs, Vector) or not isinstance(self.targets, Vector):
            raise TypeError("Inputs and targets must be Vector objects")


@dataclass(frozen=True, slots=True)
class LayerGradient:
    weights: Matrix
    biases: Vector


@dataclass(frozen=True, slots=True)
class NetworkGradient:
    mean_loss: float
    layers: tuple[LayerGradient, ...]


@dataclass(frozen=True, slots=True)
class NetworkTrainingResult:
    model: DenseNetwork
    loss_history: tuple[float, ...]


def _data(network: DenseNetwork, examples: Iterable[NetworkExample],
          loss: Loss) -> tuple[NetworkExample, ...]:
    if not isinstance(network, DenseNetwork):
        raise TypeError("Expected a DenseNetwork")
    if not isinstance(loss, Loss):
        raise TypeError("Expected a Loss")
    data = tuple(examples)
    if not data:
        raise ValueError("Dataset must not be empty")
    for example in data:
        if not isinstance(example, NetworkExample):
            raise TypeError("Expected NetworkExample objects")
        if example.inputs.size != network.input_size or example.targets.size != network.output_size:
            raise ShapeError("Example dimensions differ from the network's input/output")
    return data


def _avg(values: Iterable[float], count: int) -> float:
    return _result(fsum(_result(v/count) for v in values))


def _hadamard(a: Vector, b: Vector) -> Vector:
    if a.size != b.size:
        raise ShapeError("Hadamard product requires equal dimensions")
    return Vector(_result(x*y) for x, y in zip(a.values, b.values))


def _sample_gradient(network: DenseNetwork, example: NetworkExample,
                     loss: Loss) -> NetworkGradient:
    traces = network.evaluate(example.inputs)
    output = traces[-1].output
    q = output.size
    sample_loss = _avg((loss(v, y) for v, y in zip(output.values, example.targets.values)), q)
    # dJ/da at output: loss mean across q output coordinates.
    upstream = Vector(loss.derivative(v, y)/q
                      for v, y in zip(output.values, example.targets.values))
    gradients = []
    # Backpropagate from last layer to first, using ONLY the current weights.
    for index in range(len(network.layers)-1, -1, -1):
        layer, trace = network.layers[index], traces[index]
        slopes = Vector(layer.activation.derivative(z) for z in trace.preactivation.values)
        delta = _hadamard(upstream, slopes)  # dJ/dz
        dw = Matrix((_result(d*x) for x in trace.inputs.values) for d in delta.values)
        gradients.append(LayerGradient(dw, delta))
        if index > 0:
            upstream = layer.weights.transpose().matvec(delta)  # dJ/da_previous
    return NetworkGradient(sample_loss, tuple(reversed(gradients)))


def _batch(network: DenseNetwork, data: tuple[NetworkExample, ...], loss: Loss) -> NetworkGradient:
    samples = [_sample_gradient(network, example, loss) for example in data]
    n = len(samples)
    layers = []
    for index, layer in enumerate(network.layers):
        m, d = layer.weights.shape
        weights = Matrix(
            [_avg((g.layers[index].weights.rows[i][j] for g in samples), n) for j in range(d)]
            for i in range(m)
        )
        biases = Vector(_avg((g.layers[index].biases.values[i] for g in samples), n)
                        for i in range(m))
        layers.append(LayerGradient(weights, biases))
    return NetworkGradient(_avg((sample.mean_loss for sample in samples), n), tuple(layers))


def network_batch_gradient(network: DenseNetwork, examples: Iterable[NetworkExample],
                           loss: Loss = Loss.HALF_SQUARED) -> NetworkGradient:
    """Gradient of the mean loss over examples AND output coordinates."""
    return _batch(network, _data(network, examples, loss), loss)


def network_mean_loss(network: DenseNetwork, examples: Iterable[NetworkExample],
                      loss: Loss = Loss.HALF_SQUARED) -> float:
    data = _data(network, examples, loss)
    return _avg((_avg((loss(v, y) for v, y in zip(network.forward(e.inputs).values,
                                                e.targets.values)), network.output_size)
                 for e in data), len(data))


def train_network(network: DenseNetwork, examples: Iterable[NetworkExample],
                  config: TrainingConfig) -> NetworkTrainingResult:
    """Full-batch descent with simultaneous updates of every layer."""
    if not isinstance(config, TrainingConfig):
        raise TypeError("Expected a TrainingConfig")
    data = _data(network, examples, config.loss)
    state = network
    gradient = _batch(state, data, config.loss)
    history = [gradient.mean_loss]
    for _ in range(config.epochs):
        state = DenseNetwork(
            DenseLayer(
                layer.weights.subtract(g.weights.scale(config.learning_rate)),
                layer.biases.subtract(g.biases.scale(config.learning_rate)),
                layer.activation,
            )
            for layer, g in zip(state.layers, gradient.layers)
        )
        gradient = _batch(state, data, config.loss)
        history.append(gradient.mean_loss)
    return NetworkTrainingResult(state, tuple(history))
