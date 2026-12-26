"""Scalar activation functions and their analytic derivatives.

All public methods accept finite real inputs, reject booleans and return floats.
No automatic differentiation, pretrained model or external dependency is used.
"""
from __future__ import annotations

from enum import Enum
from math import exp, tanh
from numbers import Real

from .numerics import _scalar


class Activation(Enum):
    """Supported nonlinearities (identity is the linear baseline)."""

    IDENTITY = "identity"
    SIGMOID = "sigmoid"
    TANH = "tanh"
    RELU = "relu"

    def __call__(self, value: Real) -> float:
        z = _scalar(value)
        if self is Activation.IDENTITY:
            return z
        if self is Activation.SIGMOID:
            # exp is never evaluated at a large positive argument.
            if z >= 0.0:
                return 1.0 / (1.0 + exp(-z))
            e = exp(z)
            return e / (1.0 + e)
        if self is Activation.TANH:
            return tanh(z)
        if self is Activation.RELU:
            return max(0.0, z)
        raise NotImplementedError(self.value)

    def derivative(self, value: Real) -> float:
        """Derivative w.r.t. the preactivation z.

        ReLU is not differentiable at zero; this laboratory uses zero as
        its subgradient convention there.
        """
        z = _scalar(value)
        if self is Activation.IDENTITY:
            return 1.0
        if self is Activation.SIGMOID:
            # Equivalent to sigmoid(z)*(1-sigmoid(z)) over the reals.
            # Avoid cancellation when sigmoid(z) rounds to exactly one.
            e = exp(-abs(z))
            return e / (1.0 + e) ** 2
        if self is Activation.TANH:
            # Equivalent to 1-tanh(z)**2, but avoids cancellation in saturation.
            # At extremely large |z|, exp may underflow to zero (expected).
            e = exp(-2.0 * abs(z))
            return 4.0 * e / (1.0 + e) ** 2
        if self is Activation.RELU:
            return 1.0 if z > 0.0 else 0.0
        raise NotImplementedError(self.value)
