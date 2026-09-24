"""Strategy pattern for orchestrating pedagogical response synthesis.

Selects and coordinates the active MentorPolicy based on intent, learner state,
and validated evidence retrieved from the knowledge base.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.mentor.policies import (
    BaseMentorPolicy,
    CanIUsePolicy,
    HowToPolicy,
    WhatIsPolicy,
)
from app.models.knowledge import KnowledgeChunk
from app.models.learner import LearnerContext
from app.models.query import IntentType, Query
from app.models.response import MentorResponse


class BaseResponseStrategy(ABC):
    """Interface for determining and executing mentor response strategies."""

    @abstractmethod
    def formulate_response(
        self,
        query: Query,
        intent: IntentType,
        evidence: list[KnowledgeChunk],
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Synthesize a structured mentor response.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class MentorResponseStrategy(BaseResponseStrategy):
    """Orchestrates response generation across configured intent policies.

    Delegates structural constraints and prompt guidance to the appropriate
    BaseMentorPolicy instance.
    """

    def __init__(self) -> None:
        self._policies: dict[IntentType, BaseMentorPolicy] = {
            IntentType.WHAT_IS: WhatIsPolicy(),
            IntentType.CAN_I_USE: CanIUsePolicy(),
            IntentType.HOW_TO: HowToPolicy(),
        }

    def get_policy(self, intent: IntentType) -> BaseMentorPolicy:
        """Retrieve policy handler registered for the given intent.

        Args:
            intent: Target IntentType.

        Returns:
            Registered BaseMentorPolicy instance.
        """
        policy = self._policies.get(intent)
        if not policy:
            raise NotImplementedError(f"No mentor policy registered for intent: {intent}")
        return policy

    def formulate_response(
        self,
        query: Query,
        intent: IntentType,
        evidence: list[KnowledgeChunk],
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Formulates the mentor response following the assigned intent policy.

        TODO: Synthesize response via LLM provider while respecting policy rules.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError("Response formulation logic is intentionally deferred.")
