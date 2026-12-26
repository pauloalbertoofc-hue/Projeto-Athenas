"""Scalar losses and their derivatives with respect to the predicted output."""
from __future__ import annotations

from enum import Enum
from numbers import Real

from .numerics import _result, _scalar


class Loss(Enum):
    HALF_SQUARED = "half_squared"
    SQUARED = "squared"

    def __call__(self, prediction: Real, target: Real) -> float:
        error = _result(_scalar(prediction) - _scalar(target))
        if self is Loss.HALF_SQUARED:
            return _result((0.5 * error) * error)
        if self is Loss.SQUARED:
            return _result(error * error)
        raise NotImplementedError(self.value)

    def derivative(self, prediction: Real, target: Real) -> float:
        """dL/d(prediction), holding the target fixed."""
        error = _result(_scalar(prediction) - _scalar(target))
        if self is Loss.HALF_SQUARED:
            return error
        if self is Loss.SQUARED:
            return _result(2.0 * error)
        raise NotImplementedError(self.value)
