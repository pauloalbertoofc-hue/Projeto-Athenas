"""Athenas Zero: experimental numerical and single-neuron foundation."""

from .activations import Activation
from .neuron import Neuron, NeuronDerivatives, NeuronEvaluation
from .numerics import Matrix, ShapeError, Vector

__version__ = "0.0.2"
__all__ = [
    "Activation", "Matrix", "Neuron", "NeuronDerivatives",
    "NeuronEvaluation", "ShapeError", "Vector", "__version__",
]
