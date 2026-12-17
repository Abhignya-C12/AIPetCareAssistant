"""Chatbot core package for Phase 2 AI Pet Care Assistant."""

from .inference_engine import (
    BackwardChainResult,
    ForwardChainResult,
    InferenceEngine,
    InferenceResult,
    ReasoningStep,
    apply_substitution,
    backward_chain,
    forward_chain,
    is_variable,
    unify,
)
from .intent_recognition import IntentMatch, IntentRecognizer

__all__ = [
    "BackwardChainResult",
    "ForwardChainResult",
    "InferenceEngine",
    "InferenceResult",
    "IntentMatch",
    "IntentRecognizer",
    "ReasoningStep",
    "apply_substitution",
    "backward_chain",
    "forward_chain",
    "is_variable",
    "unify",
]
