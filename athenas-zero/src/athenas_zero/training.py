"""Explicit full-batch gradient descent for a single neuron.

No automatic differentiation. Every epoch evaluates the same immutable dataset,
averages per-example loss gradients, and updates all parameters simultaneously.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import fsum
from numbers import Real
from typing import Iterable

from .losses import Loss
from .neuron import Neuron
from .numerics import ShapeError, Vector, _result, _scalar


@dataclass(frozen=True, slots=True, init=False)
class Example:
    inputs: Vector
    target: float

    def __init__(self, inputs: Vector, target: Real) -> None:
        if not isinstance(inputs, Vector):
            raise TypeError("inputs must be a Vector")
        object.__setattr__(self, "inputs", inputs)
        object.__setattr__(self, "target", _scalar(target))


@dataclass(frozen=True, slots=True)
class TrainingConfig:
    epochs: int
    learning_rate: float
    loss: Loss = Loss.HALF_SQUARED

    def __post_init__(self) -> None:
        if isinstance(self.epochs, bool) or not isinstance(self.epochs, int):
            raise TypeError("epochs must be an integer")
        if self.epochs <= 0:
            raise ValueError("epochs must be positive")
        rate = _scalar(self.learning_rate)
        if rate <= 0.0:
            raise ValueError("learning_rate must be positive")
        if not isinstance(self.loss, Loss):
            raise TypeError("loss must be a Loss")
        object.__setattr__(self, "learning_rate", rate)


@dataclass(frozen=True, slots=True)
class BatchGradient:
    mean_loss: float
    weights: Vector
    bias: float


@dataclass(frozen=True, slots=True)
class TrainingResult:
    model: Neuron
    loss_history: tuple[float, ...]  # includes epoch zero (the initial model)


def _validated_data(neuron: Neuron, examples: Iterable[Example], loss: Loss) -> tuple[Example, ...]:
    if not isinstance(neuron, Neuron):
        raise TypeError("neuron must be a Neuron")
    if not isinstance(loss, Loss):
        raise TypeError("loss must be a Loss")
    data = tuple(examples)
    if not data:
        raise ValueError("dataset must not be empty")
    for sample in data:
        if not isinstance(sample, Example):
            raise TypeError("dataset members must be Example objects")
        if sample.inputs.size != neuron.weights.size:
            raise ShapeError("sample dimension does not match neuron weights")
    return data


def _mean(values: Iterable[float], count: int) -> float:
    # Divide before summation to avoid overflow of an otherwise finite mean.
    # Extremely small terms can still underflow at machine precision.
    return _result(fsum(_result(v / count) for v in values))


def mean_loss(neuron: Neuron, examples: Iterable[Example],
              loss: Loss = Loss.HALF_SQUARED) -> float:
    data = _validated_data(neuron, examples, loss)
    return _mean((loss(neuron.forward(sample.inputs), sample.target)
                  for sample in data), len(data))


def _batch_gradient(neuron: Neuron, data: tuple[Example, ...], loss: Loss) -> BatchGradient:
    per_example_loss = []
    per_example_weights = []
    per_example_bias = []
    for sample in data:
        prediction = neuron.forward(sample.inputs)
        per_example_loss.append(loss(prediction, sample.target))
        factor = loss.derivative(prediction, sample.target)
        sensitivities = neuron.derivatives(sample.inputs)
        # Chain rule: dL/dw = dL/dy * dy/dw, similarly for b.
        per_example_weights.append(sensitivities.weights.scale(factor).values)
        per_example_bias.append(_result(factor * sensitivities.bias))
    n = len(data)
    weights = Vector(_mean(column, n) for column in zip(*per_example_weights))
    return BatchGradient(
        mean_loss=_mean(per_example_loss, n),
        weights=weights,
        bias=_mean(per_example_bias, n),
    )


def batch_gradient(neuron: Neuron, examples: Iterable[Example],
                   loss: Loss = Loss.HALF_SQUARED) -> BatchGradient:
    """Analytic gradient of the mean loss across a nonempty dataset."""
    return _batch_gradient(neuron, _validated_data(neuron, examples, loss), loss)


def train(neuron: Neuron, examples: Iterable[Example], config: TrainingConfig) -> TrainingResult:
    """Return a new trained model and trajectory; never mutate the initial one."""
    if not isinstance(config, TrainingConfig):
        raise TypeError("config must be a TrainingConfig")
    # Materialize generators once and validate dimensions before updating.
    data = _validated_data(neuron, examples, config.loss)
    state = neuron
    grad = _batch_gradient(state, data, config.loss)
    history = [grad.mean_loss]
    for _ in range(config.epochs):
        # Both gradients belong to the SAME pre-update model.
        new_weights = state.weights.subtract(grad.weights.scale(config.learning_rate))
        new_bias = _result(state.bias - _result(config.learning_rate * grad.bias))
        state = Neuron(new_weights, new_bias, state.activation)
        grad = _batch_gradient(state, data, config.loss)
        history.append(grad.mean_loss)
    return TrainingResult(model=state, loss_history=tuple(history))
