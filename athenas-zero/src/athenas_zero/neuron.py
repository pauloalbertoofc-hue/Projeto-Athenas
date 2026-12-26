"""A single immutable artificial neuron with manually derived sensitivities."""
from __future__ import annotations

from dataclasses import dataclass
from numbers import Real

from .activations import Activation
from .numerics import Vector, _result, _scalar


@dataclass(frozen=True, slots=True)
class NeuronEvaluation:
    """Observable result of a forward evaluation: z and f(z)."""

    preactivation: float
    output: float


@dataclass(frozen=True, slots=True)
class NeuronDerivatives:
    """Partial derivatives of the scalar OUTPUT, not of a training loss."""

    inputs: Vector
    weights: Vector
    bias: float


@dataclass(frozen=True, slots=True, init=False)
class Neuron:
    """A neuron y = f(w^T x + b), with immutable fixed parameters."""

    weights: Vector
    bias: float
    activation: Activation

    def __init__(
        self,
        weights: Vector,
        bias: Real = 0.0,
        activation: Activation = Activation.SIGMOID,
    ) -> None:
        if not isinstance(weights, Vector):
            raise TypeError("weights must be a Vector")
        if not isinstance(activation, Activation):
            raise TypeError("activation must be an Activation")
        object.__setattr__(self, "weights", weights)
        object.__setattr__(self, "bias", _scalar(bias))
        object.__setattr__(self, "activation", activation)

    def evaluate(self, inputs: Vector) -> NeuronEvaluation:
        """Expose both the affine computation and its activated output."""
        # Vector.dot enforces the operand type and compatible dimensions.
        z = _result(self.weights.dot(inputs) + self.bias)
        return NeuronEvaluation(preactivation=z, output=self.activation(z))

    def forward(self, inputs: Vector) -> float:
        """Compute only the output, without changing parameters."""
        return self.evaluate(inputs).output

    def derivatives(self, inputs: Vector) -> NeuronDerivatives:
        """Apply the chain rule to the input, weights and bias.

        dy/dx_i = f'(z)*w_i
        dy/dw_i = f'(z)*x_i
        dy/db   = f'(z)
        """
        z = self.evaluate(inputs).preactivation
        slope = self.activation.derivative(z)
        return NeuronDerivatives(
            inputs=self.weights.scale(slope),
            weights=inputs.scale(slope),
            bias=slope,
        )
