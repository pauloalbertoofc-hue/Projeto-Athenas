"""Small, explicit, dependency-free linear algebra laboratory.

Contracts: nonempty rectangular arrays of finite real values, stored as floats.
This is a pedagogical CPU implementation, not an optimized tensor engine.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import fsum, hypot, isfinite
from numbers import Real
from typing import Iterable


class ShapeError(ValueError):
    """An operand has an invalid or incompatible dimension."""


def _scalar(value: Real) -> float:
    """Validate input, including the conversion to machine precision."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError("Expected a real number (not a boolean)")
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError("Input cannot be represented as a finite float") from exc
    if not isfinite(result):
        raise ValueError("Input must be finite")
    return result


def _result(value: float) -> float:
    """Prevent propagation of NaN or infinity after an operation."""
    if not isfinite(value):
        raise OverflowError("Operation produced a non-finite result")
    return value


def _dimension(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Dimension must be a positive integer")
    if value <= 0:
        raise ShapeError("Dimension must be positive")
    return value


def _dot(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    # The caller already checked dimensions. fsum reduces summation error,
    # but multiplication is still performed in ordinary floating point.
    return _result(fsum(_result(x * y) for x, y in zip(a, b)))


@dataclass(frozen=True, slots=True, init=False)
class Vector:
    """Immutable column vector in R^n (n >= 1)."""

    values: tuple[float, ...]

    def __init__(self, values: Iterable[Real]) -> None:
        data = tuple(_scalar(v) for v in values)
        if not data:
            raise ShapeError("Vector cannot be empty")
        object.__setattr__(self, "values", data)

    @property
    def size(self) -> int:
        return len(self.values)

    @classmethod
    def zeros(cls, size: int) -> Vector:
        return cls([0.0] * _dimension(size))

    def _check(self, other: Vector) -> None:
        if not isinstance(other, Vector):
            raise TypeError("Expected a Vector")
        if self.size != other.size:
            raise ShapeError(f"Vector dimensions differ: {self.size} and {other.size}")

    def add(self, other: Vector) -> Vector:
        self._check(other)
        return Vector(_result(x + y) for x, y in zip(self.values, other.values))

    def subtract(self, other: Vector) -> Vector:
        self._check(other)
        return Vector(_result(x - y) for x, y in zip(self.values, other.values))

    def scale(self, scalar: Real) -> Vector:
        factor = _scalar(scalar)
        return Vector(_result(factor * x) for x in self.values)

    def dot(self, other: Vector) -> float:
        self._check(other)
        return _dot(self.values, other.values)

    def norm(self) -> float:
        # hypot rescales intermediate quantities to reduce overflow/underflow.
        return _result(hypot(*self.values))


@dataclass(frozen=True, slots=True, init=False)
class Matrix:
    """Immutable dense rectangular matrix, stored by rows."""

    rows: tuple[tuple[float, ...], ...]

    def __init__(self, rows: Iterable[Iterable[Real]]) -> None:
        data = tuple(tuple(_scalar(v) for v in row) for row in rows)
        if not data or not data[0]:
            raise ShapeError("Matrix must have at least one row and one column")
        width = len(data[0])
        if any(len(row) != width for row in data):
            raise ShapeError("Matrix rows must have equal lengths")
        object.__setattr__(self, "rows", data)

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.rows[0])

    @classmethod
    def zeros(cls, rows: int, cols: int) -> Matrix:
        m, n = _dimension(rows), _dimension(cols)
        return cls([0.0] * n for _ in range(m))

    @classmethod
    def identity(cls, size: int) -> Matrix:
        n = _dimension(size)
        return cls((float(i == j) for j in range(n)) for i in range(n))

    def _check(self, other: Matrix) -> None:
        if not isinstance(other, Matrix):
            raise TypeError("Expected a Matrix")
        if self.shape != other.shape:
            raise ShapeError(f"Matrix shapes differ: {self.shape} and {other.shape}")

    def add(self, other: Matrix) -> Matrix:
        self._check(other)
        return Matrix(
            (_result(x + y) for x, y in zip(a, b))
            for a, b in zip(self.rows, other.rows)
        )

    def subtract(self, other: Matrix) -> Matrix:
        self._check(other)
        return Matrix(
            (_result(x - y) for x, y in zip(a, b))
            for a, b in zip(self.rows, other.rows)
        )

    def scale(self, scalar: Real) -> Matrix:
        factor = _scalar(scalar)
        return Matrix((_result(factor * x) for x in row) for row in self.rows)

    def transpose(self) -> Matrix:
        return Matrix(zip(*self.rows))

    def matvec(self, vector: Vector) -> Vector:
        if not isinstance(vector, Vector):
            raise TypeError("Expected a Vector")
        if self.shape[1] != vector.size:
            raise ShapeError(f"Cannot multiply {self.shape} by vector of length {vector.size}")
        return Vector(_dot(row, vector.values) for row in self.rows)

    def matmul(self, other: Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise TypeError("Expected a Matrix")
        if self.shape[1] != other.shape[0]:
            raise ShapeError(f"Incompatible product shapes: {self.shape} and {other.shape}")
        # Transpose once: each output is a dot product between a row and column.
        columns = tuple(zip(*other.rows))
        return Matrix(
            (_dot(row, column) for column in columns)
            for row in self.rows
        )
