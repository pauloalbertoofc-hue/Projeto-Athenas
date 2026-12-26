"""Athenas Zero: experimental numerical, neural and learning foundation."""

from .activations import Activation
from .losses import Loss
from .neuron import Neuron, NeuronDerivatives, NeuronEvaluation
from .numerics import Matrix, ShapeError, Vector
from .training import BatchGradient, Example, TrainingConfig, TrainingResult, batch_gradient, mean_loss, train

__version__ = "0.0.3"
__all__ = [
    "Activation", "BatchGradient", "Example", "Loss", "Matrix", "Neuron",
    "NeuronDerivatives", "NeuronEvaluation", "ShapeError", "TrainingConfig",
    "TrainingResult", "Vector", "batch_gradient", "mean_loss", "train", "__version__",
]
