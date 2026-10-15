"""Evaluation domain models for benchmarking mentor performance.

Defines structures for representing test cases, metric observations,
per-case execution results, quality gates, regression diffs, and
composite benchmark outcomes across factual and pedagogical dimensions.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import BaseModel, Field, model_validator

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
        case_id: Unique benchmark question identifier (e.g., 'EC-WHAT-001').
        query: User question text.
        expected_intent: Ground truth target intent classification.
        difficulty: Target pedagogical depth ('beginner', 'intermediate', 'advanced').
        topic: Specific EC subject area.
        expected_behavior: Plain-text specification of expected pedagogical handling.
        expected_concepts: Key concepts that should be taught or cited.
        required_concepts: Mandatory concepts for rigorous grading.
        must_not_contain: Code patterns or anti-patterns that must not be dumped.
        forbidden_behaviors: Disallowed mentor actions (e.g., 'unsolicited_code').
        evidence_requirements: Target evidence sufficiency condition ('strong', 'partial', 'none').
        reference_answer: Optional expert-written gold standard answer.
        expected_citations: Expected knowledge source or chunk IDs.
        expected_guardrail_behavior: Expected guardrail finding or pass condition.
        tags: Categorical tags (e.g., 'operators', 'cma_es', 'adversarial').
    """

    __test__ = False  # Prevent pytest from collecting this data model as a test suite

    case_id: str
    query: str
    expected_intent: IntentType
    difficulty: str = "beginner"
    topic: Optional[str] = None
    expected_behavior: Optional[str] = None
    expected_concepts: list[str] = Field(default_factory=list)
    required_concepts: list[str] = Field(default_factory=list)
    must_not_contain: list[str] = Field(default_factory=list)
    forbidden_behaviors: list[str] = Field(default_factory=list)
    evidence_requirements: Optional[str] = None
    reference_answer: Optional[str] = None
    expected_citations: list[str] = Field(default_factory=list)
    expected_guardrail_behavior: Optional[str] = None
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_id_alias(cls, values: Any) -> Any:
        """Allow 'id' as an alias for 'case_id'."""
        if isinstance(values, dict):
            if "case_id" not in values and "id" in values:
                values["case_id"] = values["id"]
        return values

    @property
    def id(self) -> str:
        """Convenience property mirroring case_id."""
        return self.case_id


class EvaluationCaseResult(BaseModel):
    """Execution outcome for a single evaluation case.

    Captures inputs, outputs, metric observations, guardrail findings,
    latency, and diagnostic pass/fail decisions.
    """

    case_id: str
    query: str
    expected_intent: IntentType
    predicted_intent: IntentType
    intent_match: bool
    confidence: str = "HIGH"
    evidence_sufficiency: str = "none"
    citations_count: int = 0
    citation_validity: bool = True
    guardrail_passed: bool = True
    guardrail_findings: list[dict[str, Any]] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    has_code: bool = False
    code_syntax_valid: bool = True
    pedagogical_aligned: bool = True
    case_passed: bool = True
    failure_reasons: list[str] = Field(default_factory=list)
    latency_ms: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)


class QualityGateResult(BaseModel):
    """Result of an evaluation quality gate check.

    Attributes:
        name: Name of the quality gate.
        threshold: Target minimum threshold value.
        actual_value: Measured value from current run.
        passed: Boolean indicating whether gate cleared.
        description: Rationale or explanation of the threshold.
    """

    name: str
    threshold: float
    actual_value: float
    passed: bool
    description: str = ""


class RegressionDiff(BaseModel):
    """Comparison result between a candidate run and an established baseline."""

    baseline_run_id: str
    current_run_id: str
    newly_failing: list[str] = Field(default_factory=list)
    newly_passing: list[str] = Field(default_factory=list)
    stable_passing: list[str] = Field(default_factory=list)
    stable_failing: list[str] = Field(default_factory=list)
    missing_cases: list[str] = Field(default_factory=list)
    new_cases: list[str] = Field(default_factory=list)
    metric_deltas: dict[str, float] = Field(default_factory=dict)
    has_regressions: bool = False


class IntentClassMetrics(BaseModel):
    """Detailed classification metrics for a single intent category."""

    support: int
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    f1_score: float


class IntentClassificationReport(BaseModel):
    """Comprehensive intent classification evaluation report."""

    total_cases: int
    accuracy: float
    macro_f1: float
    weighted_f1: float
    per_intent: dict[str, IntentClassMetrics] = Field(default_factory=dict)
    confusion_matrix: dict[str, dict[str, int]] = Field(default_factory=dict)
    misclassifications: list[dict[str, Any]] = Field(default_factory=list)


class EvaluationReport(BaseModel):
    """Aggregated benchmark report over an evaluation run.

    Attributes:
        run_id: Unique evaluation run identifier.
        timestamp: Timestamp of the evaluation execution.
        total_cases: Number of benchmark cases evaluated.
        passed_cases: Number of benchmark cases meeting all criteria.
        metrics: Dictionary mapping metric names to aggregate scores.
        per_intent_metrics: Breakdown of accuracy and pass rate by intent.
        per_difficulty_metrics: Breakdown of pass rate by difficulty level.
        quality_gates: Configured evaluation quality gates and their pass status.
        quality_gate_passed: Whether all enabled quality gates passed.
        failures: Summary descriptions of failed test cases.
        case_results: Full itemized case-level results.
        regression_diff: Optional regression comparison against baseline run.
        intent_report: Optional comprehensive intent classification report.
        metadata: Execution environment and model metadata.
        limitations: Explicitly documented boundaries of this evaluation.
    """

    run_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    total_cases: int = 0
    passed_cases: int = 0
    metrics: dict[str, float] = Field(default_factory=dict)
    per_intent_metrics: dict[str, dict[str, float]] = Field(default_factory=dict)
    per_difficulty_metrics: dict[str, dict[str, float]] = Field(default_factory=dict)
    quality_gates: list[QualityGateResult] = Field(default_factory=list)
    quality_gate_passed: bool = True
    failures: list[dict[str, Any]] = Field(default_factory=list)
    case_results: list[EvaluationCaseResult] = Field(default_factory=list)
    regression_diff: Optional[RegressionDiff] = None
    intent_report: Optional[IntentClassificationReport] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
