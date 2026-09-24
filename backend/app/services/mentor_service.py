"""Central orchestration service coordinating end-to-end mentoring workflows.

Coordinates:
    LearnerContext -> Intent -> Planning -> Retrieval -> Evidence ->
    Mentor Policy -> Generation -> Guardrails -> Self-Evaluation -> Response.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.models.learner import LearnerContext
from app.models.query import Query
from app.models.response import MentorResponse


class BaseMentorService(ABC):
    """Abstract interface for the mentor orchestration service."""

    @abstractmethod
    def process_query(
        self,
        query: Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Processes a query through the full mentoring lifecycle.

        Raises:
            NotImplementedError: Implementation is intentionally deferred.
        """
        raise NotImplementedError


class MentorService(BaseMentorService):
    """Coordinates lifecycle components without implementing domain logic directly.

    Delegates to injected router, planner, retriever, evidence selector,
    policy engine, LLM provider, guardrails, and evaluator.
    """

    def __init__(
        self,
        router: Optional[object] = None,
        planner: Optional[object] = None,
        retriever: Optional[object] = None,
        evidence_selector: Optional[object] = None,
        mentor_engine: Optional[object] = None,
        guardrail_pipeline: Optional[object] = None,
        evaluator: Optional[object] = None,
    ) -> None:
        self.router = router
        self.planner = planner
        self.retriever = retriever
        self.evidence_selector = evidence_selector
        self.mentor_engine = mentor_engine
        self.guardrail_pipeline = guardrail_pipeline
        self.evaluator = evaluator

    def process_query(
        self,
        query: Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Orchestrates query handling through the lifecycle pipeline.

        TODO: Implement orchestration pipeline in Stage 10.

        Raises:
            NotImplementedError: Pipeline execution is intentionally deferred.
        """
        raise NotImplementedError("MentorService orchestration is intentionally deferred.")
