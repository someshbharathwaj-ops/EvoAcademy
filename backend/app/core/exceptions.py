"""Core domain exceptions for the Evolutionary Algorithm Mentor Surrogate.

Provides a unified exception hierarchy so that components can raise specialized,
well-typed errors that the orchestrator or API layer can catch cleanly.
"""


class MentorSystemError(Exception):
    """Base exception for all domain-specific errors in the mentor system."""

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigurationError(MentorSystemError):
    """Raised when application or component configuration is invalid or missing."""
    pass


class RoutingError(MentorSystemError):
    """Raised when intent classification or query routing encounters a failure."""
    pass


class KnowledgeError(MentorSystemError):
    """Raised when knowledge retrieval, indexing, or source resolution fails."""
    pass


class GuardrailViolationError(MentorSystemError):
    """Raised when a candidate response fails factual, pedagogical, or code safety checks."""
    pass


class LLMProviderError(MentorSystemError):
    """Raised when interacting with an underlying LLM or embedding provider fails."""
    pass


class ModelUnavailableError(LLMProviderError):
    """Raised when a requested local model, weights, or inference runtime is unavailable."""
    pass


class EvaluationError(MentorSystemError):
    """Raised when running benchmark or response evaluation pipelines."""
    pass
