"""Athenas Zero: independent numerical and neural-learning laboratory."""
from .activations import Activation
from .knowledge import (
    Answer, Fact, InferenceLimitError, InferenceLimits, InferenceResult,
    KnowledgeBase, Literal, ProofStep, Rule, TruthStatus, Variable,
)
from .losses import Loss
from .network import (
    DenseLayer, DenseNetwork, LayerGradient, LayerTrace, NetworkExample,
    NetworkGradient, NetworkTrainingResult, network_batch_gradient,
    network_mean_loss, train_network,
)
from .neuron import Neuron, NeuronDerivatives, NeuronEvaluation
from .numerics import Matrix, ShapeError, Vector
from .training import BatchGradient, Example, TrainingConfig, TrainingResult, batch_gradient, mean_loss, train

__version__ = "0.0.5"
__all__ = [
    "Activation", "Answer", "Fact", "InferenceLimitError", "InferenceLimits",
    "InferenceResult", "KnowledgeBase", "Literal", "ProofStep", "Rule", "TruthStatus", "Variable",
    "BatchGradient", "DenseLayer", "DenseNetwork", "Example",
    "LayerGradient", "LayerTrace", "Loss", "Matrix", "NetworkExample",
    "NetworkGradient", "NetworkTrainingResult", "Neuron", "NeuronDerivatives",
    "NeuronEvaluation", "ShapeError", "TrainingConfig", "TrainingResult", "Vector",
    "batch_gradient", "mean_loss", "network_batch_gradient", "network_mean_loss",
    "train", "train_network", "__version__",
]
