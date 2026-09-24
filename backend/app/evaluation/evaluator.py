"""Core evaluation orchestrator for the mentor surrogate system.

Evaluates synthesized responses against multi-dimensional metrics
and benchmark suites.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from app.evaluation.metrics import BaseMetric
from app.models.evaluation import MetricResult
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query
from app.models.response import MentorResponse


class BaseEvaluator(ABC):
    """Abstract interface for evaluating candidate responses."""

    @abstractmethod
    def evaluate(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> list[MetricResult]:
        """Run all configured evaluation metrics against a query/response pair.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class MentorEvaluator(BaseEvaluator):
    """Evaluates mentor output against pedagogical, factual, and algorithmic benchmarks.

    Implementation intentionally deferred.
    """

    def __init__(self, metrics: Optional[list[BaseMetric]] = None) -> None:
        self.metrics = metrics or []

    def evaluate(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> list[MetricResult]:
        """Executes registered metrics over the candidate response.

        TODO: Implement evaluation harness in Phase 5.

        Raises:
            NotImplementedError: Evaluation execution is intentionally deferred.
        """
        raise NotImplementedError("MentorEvaluator evaluation is intentionally deferred to Phase 5.")
