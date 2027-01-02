"""Athenas Zero: independent numerical and neural-learning laboratory."""
from .activations import Activation
from .attention import AttentionGradient, AttentionResult, causal_attention, causal_attention_backward
from .transformer import CausalTransformer, TransformerTrainingResult, train_transformer
from .corpus import Corpus, Document, load_corpus
from .language_model import (Completion, ContextDataset, ContextGroup, EpochResult,
                             LanguageTrainingResult, NeuralLanguageModel, train_language_model)
from .ngram import LanguageMetrics, NGramModel
from .tokenization import BOS, EOS, Tokenizer
from .knowledge import (
    Answer, Fact, InferenceLimitError, InferenceLimits, InferenceResult,
    KnowledgeBase, Literal, ProofStep, Rule, TruthStatus, Variable,
)
from .certificate import CertificateCode, CertificateIssue, CertificateResult, verify_certificate
from .integration import (AthenasEngine, Draft, EngineResult, IssueKind, NeuralPhraseRanker,
                          PhraseChoice, PhraseScore, QueryRequest, Review, ReviewIssue, RunStatus,
                          choose_phrasing, formulations, grounded_draft, review_draft)
from .portuguese import (ControlledPortuguese, Entity, Interpretation, InterpretationCandidate,
                         InterpretationReason, InterpretationStatus, PortugueseLexicon, Relation,
                         interpretation_to_object)
from .composition import (BatchInterpretation, BatchReason, ClauseDiagnostic, PortugueseComposition,
                          QueryPlan, ReferenceContext, batch_to_object)
from .semantic import (SemanticLabel, SemanticSample, SemanticMLP, feature_keys, propose,
                       sample_loss_and_gradient, train_semantic)
from .robust_semantic import RejectBand, SelectiveSemanticModel
from .semantic_critic import (RecurrentCritic, SemanticReview, critic_loss_gradient, critic_vocabulary,
                              proposer_fingerprint, review_labels, train_critic)
from .temporal import State, EventAlias, Event, TemporalContract, temporal_agreement
from .event_learning import (EventClass, EventSample, EventNet, EventPolicy, LearnedEvents,
                             event_classes, event_features, event_loss_gradient, train_events, temporal_fingerprint)
from .operator_scope import (OperatorGrammar, ScopeNode, ScopeError, parse_scope, evaluate_tree, interpret_operator_state,
    MarkerSample, MarkerNet, MarkerPolicy, TreePolicy, OperatorProposer, marker_features, marker_loss_gradient, train_marker)
from .structured_scope import (SetExample, SetNet, SetPolicy, StructuredProposer, lexical_signature, group_trees, set_loss_gradient, train_sets)
from .context_scope import (ContextSample, ContextNet, LatticePolicy, ContextProposer, context_features, context_loss_gradient, train_context)
from .implicit_scope import (FlatNode, SpanSample, SpanNet, SpanPolicy, ImplicitProposer, flat_tokens, chart, span_loss_gradient, train_spans)
from .scope_modality import ScopeLinear, AttentiveScope, ScopeEvents, scope_features, token_features, scope_loss_gradient, train_scope
from .modality import ModalEvents, ModalityNet, ModalityPolicy, ModalitySample, modality_features, modality_loss_gradient, train_modality
from .factored_events import FactoredEventNet, SequencePolicy, ConditionalEvents, factored_loss_gradient, train_factored_events
from .losses import Loss
from .network import (
    DenseLayer, DenseNetwork, LayerGradient, LayerTrace, NetworkExample,
    NetworkGradient, NetworkTrainingResult, network_batch_gradient,
    network_mean_loss, train_network,
)
from .neuron import Neuron, NeuronDerivatives, NeuronEvaluation
from .numerics import Matrix, ShapeError, Vector
from .training import BatchGradient, Example, TrainingConfig, TrainingResult, batch_gradient, mean_loss, train

from .recovery import RoleExample, RoleNet, RecoveryProposer, train_roles, role_gradient

from .factor_scope import FrameGate, FactorScopeProposer, local_features, frame_key

from .constituent_scope import LicenseTable, ConstituentProposer, constituent_key

from .functional_scope import ModifierLexicon, FunctionalScopeProposer, functional_key

from .contextual_function import ContextModel, ContextualFunctionProposer

__version__ = "0.2.35"
__all__ = [
    "ContextModel", "ContextualFunctionProposer",
    "ModifierLexicon", "FunctionalScopeProposer", "functional_key",
    "LicenseTable", "ConstituentProposer", "constituent_key",
    "FrameGate", "FactorScopeProposer", "local_features", "frame_key",
    "RoleExample", "RoleNet", "RecoveryProposer", "train_roles", "role_gradient",
    "SetExample", "SetNet", "SetPolicy", "StructuredProposer", "lexical_signature", "group_trees", "set_loss_gradient", "train_sets",
    "ContextSample", "ContextNet", "LatticePolicy", "ContextProposer", "context_features", "context_loss_gradient", "train_context",
    "FlatNode", "SpanSample", "SpanNet", "SpanPolicy", "ImplicitProposer", "flat_tokens", "chart", "span_loss_gradient", "train_spans",
    "OperatorGrammar", "ScopeNode", "ScopeError", "parse_scope", "evaluate_tree", "interpret_operator_state",
    "MarkerSample", "MarkerNet", "MarkerPolicy", "TreePolicy", "OperatorProposer", "marker_features", "marker_loss_gradient", "train_marker",
    "ScopeLinear", "AttentiveScope", "ScopeEvents", "scope_features", "token_features", "scope_loss_gradient", "train_scope",
    "ModalEvents", "ModalityNet", "ModalityPolicy", "ModalitySample", "modality_features", "modality_loss_gradient", "train_modality",
    "FactoredEventNet", "SequencePolicy", "ConditionalEvents", "factored_loss_gradient", "train_factored_events",
    "EventClass", "EventSample", "EventNet", "EventPolicy", "LearnedEvents",
    "event_classes", "event_features", "event_loss_gradient", "train_events", "temporal_fingerprint",
    "State", "EventAlias", "Event", "TemporalContract", "temporal_agreement",
    "RecurrentCritic", "SemanticReview", "critic_loss_gradient", "critic_vocabulary",
    "proposer_fingerprint", "review_labels", "train_critic",
    "RejectBand", "SelectiveSemanticModel",
    "SemanticLabel", "SemanticSample", "SemanticMLP", "feature_keys", "propose",
    "sample_loss_and_gradient", "train_semantic",
    "BatchInterpretation", "BatchReason", "ClauseDiagnostic", "PortugueseComposition",
    "QueryPlan", "ReferenceContext", "batch_to_object",
    "ControlledPortuguese", "Entity", "Interpretation", "InterpretationCandidate",
    "InterpretationReason", "InterpretationStatus", "PortugueseLexicon", "Relation",
    "interpretation_to_object",
    "CertificateCode", "CertificateIssue", "CertificateResult", "verify_certificate",
    "AthenasEngine", "Draft", "EngineResult", "IssueKind", "NeuralPhraseRanker",
    "PhraseChoice", "PhraseScore", "QueryRequest", "Review", "ReviewIssue", "RunStatus",
    "choose_phrasing", "formulations", "grounded_draft", "review_draft",
    "AttentionGradient", "AttentionResult", "causal_attention", "causal_attention_backward",
    "CausalTransformer", "TransformerTrainingResult", "train_transformer",
    "Completion", "ContextDataset", "ContextGroup", "EpochResult", "LanguageTrainingResult",
    "NeuralLanguageModel", "train_language_model",
    "Activation", "BOS", "EOS", "Corpus", "Document", "LanguageMetrics",
    "NGramModel", "Tokenizer", "load_corpus", "Answer", "Fact", "InferenceLimitError", "InferenceLimits",
    "InferenceResult", "KnowledgeBase", "Literal", "ProofStep", "Rule", "TruthStatus", "Variable",
    "BatchGradient", "DenseLayer", "DenseNetwork", "Example",
    "LayerGradient", "LayerTrace", "Loss", "Matrix", "NetworkExample",
    "NetworkGradient", "NetworkTrainingResult", "Neuron", "NeuronDerivatives",
    "NeuronEvaluation", "ShapeError", "TrainingConfig", "TrainingResult", "Vector",
    "batch_gradient", "mean_loss", "network_batch_gradient", "network_mean_loss",
    "train", "train_network", "__version__",
]
