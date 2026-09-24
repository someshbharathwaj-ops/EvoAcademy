"""Intent classification and query routing module.

Responsible for discerning learner intent behind evolutionary algorithm inquiries
(e.g., conceptual questions vs. applicability vs. procedural how-to).
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.models.query import IntentType, Query


class BaseIntentClassifier(ABC):
    """Abstract interface for intent classification strategies."""

    @abstractmethod
    def classify(self, query: str | Query) -> IntentType:
        """Classify a raw query or Query object into an IntentType.

        Args:
            query: User question string or Query domain model.

        Returns:
            Resolved IntentType classification.

        Raises:
            NotImplementedError: Implementation is intentionally deferred.
        """
        raise NotImplementedError


class IntentClassifier(BaseIntentClassifier):
    """Classifies user questions into supported mentor intents.

    Initial active intents:
        - WHAT_IS: Conceptual inquiries requiring definition, intuition, and small examples.
        - CAN_I_USE: Applicability inquiries analyzing fitness landscape suitability.
        - HOW_TO: Procedural inquiries requiring pedagogical problem formulation.

    Future intents to be supported:
        - WHY, COMPARE, DEBUG, RESEARCH, MATHEMATICAL, IMPLEMENTATION, PAPER_EXPLANATION.

    Implementation intentionally deferred.
    """

    def __init__(self, confidence_threshold: float = 0.70) -> None:
        self.confidence_threshold = confidence_threshold

    def classify(self, query: str | Query) -> IntentType:
        """Dispatches classification to the underlying model or rule-engine.

        TODO: Implement intent classification logic using embedding similarity,
        few-shot prompt templates, or a fine-tuned lightweight classifier.

        Args:
            query: User query text or Query model.

        Returns:
            Classified IntentType.

        Raises:
            NotImplementedError: Classification logic is not yet implemented.
        """
        # Placeholder: Intent classification will be implemented in Phase 1.
        raise NotImplementedError("Intent classification logic is intentionally deferred.")
