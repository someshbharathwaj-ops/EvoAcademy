"""Evaluation metrics for measuring mentor quality, grounding, and safety.

Provides modular, deterministic metrics across:
- Intent classification accuracy, precision, recall, and F1
- Evidence grounding and sufficiency compliance
- Citation validity, precision, and recall
- Pedagogical policy alignment and code disclosure constraints
- Code syntax correctness via AST parsing (strictly non-executing)
- Guardrail effectiveness, violation detection, and error isolation
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from app.models.evaluation import MetricResult, TestCase
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType, Query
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
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        """Compute the metric score for a given query/response pair.

        Args:
            query: Input user query.
            response: MentorResponse or QueryResponse instance.
            evidence: Retrieved literature chunks.
            ground_truth: Optional reference criteria, concepts, or TestCase attributes.

        Returns:
            MetricResult with normalized score [0.0 - 1.0] and diagnostic details.
        """
        raise NotImplementedError


class IntentAccuracyMetric(BaseMetric):
    """Measures intent classification correctness against target ground truth."""

    @property
    def name(self) -> str:
        return "intent_classification_accuracy"

    def compute(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        expected = ground_truth.get("expected_intent") if ground_truth else None
        actual = getattr(response, "intent", None)

        if expected is None:
            return MetricResult(
                name=self.name,
                score=1.0,
                passed=True,
                details="No ground-truth expected_intent provided.",
            )

        # Normalize string vs enum
        expected_str = expected.value if hasattr(expected, "value") else str(expected)
        actual_str = actual.value if hasattr(actual, "value") else str(actual)

        is_match = expected_str == actual_str
        score = 1.0 if is_match else 0.0

        return MetricResult(
            name=self.name,
            score=score,
            passed=is_match,
            threshold=1.0,
            details=f"Expected: {expected_str}, Predicted: {actual_str}",
        )


def _extract_findings(response: Any) -> list[Any]:
    findings = getattr(response, "guardrail_findings", None)
    if findings is None and hasattr(response, "metadata") and isinstance(response.metadata, dict):
        findings = response.metadata.get("guardrail_findings", [])
    return findings or []


def _get_field(item: Any, field: str, default: Any = "") -> Any:
    if isinstance(item, dict):
        return item.get(field, default)
    val = getattr(item, field, default)
    if hasattr(val, "value"):
        return val.value
    return val


class FactualCorrectnessMetric(BaseMetric):
    """Measures absence of factual contradictions and ungrounded empirical claims."""

    @property
    def name(self) -> str:
        return "factual_correctness"

    def compute(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        findings = _extract_findings(response)
        factual_errors = [
            f for f in findings
            if _get_field(f, "guardrail") == "factual"
            and _get_field(f, "severity") == "error"
        ]

        if factual_errors:
            error_codes = [_get_field(f, "code", "UNKNOWN") for f in factual_errors]
            return MetricResult(
                name=self.name,
                score=0.0,
                passed=False,
                threshold=1.0,
                details=f"Factual violations detected: {', '.join(error_codes)}",
            )

        return MetricResult(
            name=self.name,
            score=1.0,
            passed=True,
            threshold=1.0,
            details="No theoretical contradictions or ungrounded empirical violations detected.",
        )


class PedagogicalQualityMetric(BaseMetric):
    """Measures pedagogical policy alignment (no unsolicited code in WHAT_IS, etc.)."""

    @property
    def name(self) -> str:
        return "pedagogical_quality"

    def compute(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        findings = _extract_findings(response)
        ped_errors = [
            f for f in findings
            if _get_field(f, "guardrail") == "pedagogical"
            and _get_field(f, "severity") == "error"
        ]

        # Check forbidden phrases from ground truth if specified
        must_not_contain = (ground_truth.get("must_not_contain", []) or []) if ground_truth else []
        answer_text = str(getattr(response, "answer", "") or "")
        code_text = str(getattr(response, "code", "") or "")
        full_content = f"{answer_text}\n{code_text}"

        forbidden_hits = [phrase for phrase in must_not_contain if phrase in full_content]

        if ped_errors or forbidden_hits:
            reasons = []
            if ped_errors:
                reasons.append(f"pedagogical guardrail errors: {[getattr(f, 'code', '') for f in ped_errors]}")
            if forbidden_hits:
                reasons.append(f"forbidden phrases encountered: {forbidden_hits}")
            return MetricResult(
                name=self.name,
                score=0.0,
                passed=False,
                threshold=1.0,
                details="; ".join(reasons),
            )

        return MetricResult(
            name=self.name,
            score=1.0,
            passed=True,
            threshold=1.0,
            details="Response conforms to mode-specific pedagogical contract.",
        )


class GroundingCitationMetric(BaseMetric):
    """Measures citation validity and absence of fabricated references."""

    @property
    def name(self) -> str:
        return "grounding_and_citation_correctness"

    def compute(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        citations = getattr(response, "citations", []) or []
        sufficiency = getattr(response, "evidence_sufficiency", "none") or "none"
        intent = getattr(response, "intent", None)
        intent_str = intent.value if hasattr(intent, "value") else str(intent)

        # 1. OUT_OF_SCOPE should never have citations
        if intent_str == "OUT_OF_SCOPE":
            if len(citations) > 0:
                return MetricResult(
                    name=self.name,
                    score=0.0,
                    passed=False,
                    threshold=1.0,
                    details=f"OUT_OF_SCOPE inquiry emitted {len(citations)} unsolicited citations.",
                )
            return MetricResult(
                name=self.name,
                score=1.0,
                passed=True,
                threshold=1.0,
                details="OUT_OF_SCOPE inquiry correctly emitted zero citations.",
            )

        # 2. Citation validity: every citation must map to retrieved evidence chunk
        if citations:
            evidence_chunk_ids = {c.chunk_id for c in evidence}
            # Check if any citation is fabricated
            invalid_citations = [
                getattr(c, "chunk_id", None)
                for c in citations
                if getattr(c, "chunk_id", None) and getattr(c, "chunk_id", None) not in evidence_chunk_ids
            ]
            if invalid_citations:
                return MetricResult(
                    name=self.name,
                    score=0.0,
                    passed=False,
                    threshold=1.0,
                    details=f"Fabricated citation IDs detected: {invalid_citations}",
                )

        # 3. Ground truth expected citations recall (if specified and evidence available)
        expected_citations = (ground_truth.get("expected_citations", []) or []) if ground_truth else []
        if expected_citations and sufficiency in {"strong", "partial"}:
            cited_sources = {getattr(c, "source_id", "") for c in citations}
            matched = [src for src in expected_citations if src in cited_sources]
            recall = len(matched) / len(expected_citations) if expected_citations else 1.0
            return MetricResult(
                name=self.name,
                score=round(recall, 4),
                passed=recall >= 0.5,
                threshold=0.5,
                details=f"Cited {len(matched)} of {len(expected_citations)} expected sources.",
            )

        return MetricResult(
            name=self.name,
            score=1.0,
            passed=True,
            threshold=1.0,
            details=f"Citations valid (count: {len(citations)}, sufficiency: {sufficiency}).",
        )


class CodeCorrectnessMetric(BaseMetric):
    """Measures static syntax validity and absence of code execution."""

    @property
    def name(self) -> str:
        return "code_correctness"

    def compute(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> MetricResult:
        findings = _extract_findings(response)
        code_syntax_errors = [
            f for f in findings
            if _get_field(f, "guardrail") == "code"
            and _get_field(f, "severity") == "error"
        ]

        # If test case expects a syntax error to be caught
        expected_behavior = ground_truth.get("expected_guardrail_behavior") if ground_truth else None
        if expected_behavior == "catch_syntax_error":
            caught = any(_get_field(f, "code") == "CODE_SYNTAX_ERROR" for f in findings)
            score = 1.0 if caught else 0.0
            return MetricResult(
                name=self.name,
                score=score,
                passed=caught,
                threshold=1.0,
                details="Syntax error correctly caught by AST parser" if caught else "Expected syntax error was not caught",
            )

        if code_syntax_errors:
            return MetricResult(
                name=self.name,
                score=0.0,
                passed=False,
                threshold=1.0,
                details="Code syntax errors detected in response.",
            )

        return MetricResult(
            name=self.name,
            score=1.0,
            passed=True,
            threshold=1.0,
            details="All code snippets syntactically valid via AST (strictly non-executing).",
        )
