"""Evaluation metrics for measuring mentor quality and grounding.

Defines target metrics across classification accuracy, factual grounding,
pedagogical structure, citation veracity, and code safety.
"""

from abc import ABC, abstractmethod
from typing import Any

from app.models.evaluation import MetricResult
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query
from app.models.response import MentorResponse


class BaseMetric(ABC):
    """Abstract interface for an individual evaluation metric."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier of the metric."""
        raise NotImplementedError

    @abstractmethod
    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        """Compute the metric score for a given query/response pair.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class IntentAccuracyMetric(BaseMetric):
    """Measures precision of intent classification against ground truth."""

    @property
    def name(self) -> str:
        return "intent_classification_accuracy"

    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        # TODO: Implement metric computation in Phase 5
        raise NotImplementedError("Metric computation deferred to Phase 5.")


class FactualCorrectnessMetric(BaseMetric):
    """Measures factual correctness against verified literature."""

    @property
    def name(self) -> str:
        return "factual_correctness"

    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        # TODO: Implement metric computation in Phase 5
        raise NotImplementedError("Metric computation deferred to Phase 5.")


class PedagogicalQualityMetric(BaseMetric):
    """Measures compliance with mentoring principles (socratic, non-dumping)."""

    @property
    def name(self) -> str:
        return "pedagogical_quality"

    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        # TODO: Implement metric computation in Phase 5
        raise NotImplementedError("Metric computation deferred to Phase 5.")


class GroundingCitationMetric(BaseMetric):
    """Measures citation accuracy and absence of hallucinated references."""

    @property
    def name(self) -> str:
        return "grounding_and_citation_correctness"

    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        # TODO: Implement metric computation in Phase 5
        raise NotImplementedError("Metric computation deferred to Phase 5.")


class CodeCorrectnessMetric(BaseMetric):
    """Measures whether code runs, solves the problem, and matches the algorithm."""

    @property
    def name(self) -> str:
        return "code_correctness"

    def compute(
        self,
        query: Query,
        response: MentorResponse,
        evidence: list[KnowledgeChunk],
        ground_truth: dict[str, Any] | None = None,
    ) -> MetricResult:
        # TODO: Implement metric computation in Phase 5
        raise NotImplementedError("Metric computation deferred to Phase 5.")
