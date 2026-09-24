"""Evaluation domain models for benchmarking mentor performance.

Defines structures for representing test cases, metric observations,
and composite benchmark outcomes across factual and pedagogical dimensions.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.models.query import IntentType


class MetricResult(BaseModel):
    """Result of a single evaluation metric assessment.

    Attributes:
        name: Name of the metric (e.g., 'intent_accuracy', 'pedagogical_alignment').
        score: Computed score value [0.0 - 1.0].
        threshold: Minimum acceptable passing score.
        passed: Boolean indicating whether threshold was satisfied.
        details: Diagnostic feedback or evidence snippet.
    """

    name: str
    score: float
    threshold: float = 0.80
    passed: bool = True
    details: Optional[str] = None


class TestCase(BaseModel):
    """A benchmark test case item representing a target question and expected behaviour.

    Attributes:
        case_id: Unique benchmark question identifier.
        query: User question text.
        expected_intent: Ground truth target intent classification.
        expected_concepts: Key concepts that should be taught or cited.
        must_not_contain: Code patterns or anti-patterns that must not be dumped.
        tags: Categorical tags (e.g., 'genetic_drift', 'continuous_optimization').
    """

    __test__ = False  # Prevent pytest from collecting this data model as a test suite

    case_id: str
    query: str
    expected_intent: IntentType
    expected_concepts: list[str] = Field(default_factory=list)
    must_not_contain: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class EvaluationReport(BaseModel):
    """Aggregated benchmark report over an evaluation run.

    Attributes:
        run_id: Unique evaluation run identifier.
        timestamp: Timestamp of the evaluation execution.
        total_cases: Number of benchmark cases evaluated.
        passed_cases: Number of benchmark cases meeting criteria.
        metrics: Dictionary mapping metric names to aggregate scores.
        failures: Summary descriptions of failed test cases.
        metadata: Execution environment and model metadata.
    """

    run_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    total_cases: int = 0
    passed_cases: int = 0
    metrics: dict[str, float] = Field(default_factory=dict)
    failures: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
