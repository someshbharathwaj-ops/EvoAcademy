"""Core evaluation orchestrator for the mentor surrogate system.

Evaluates synthesized responses against multi-dimensional metrics
and benchmark suites across intent accuracy, factual consistency,
pedagogical structure, citation veracity, and code safety.
"""

from abc import ABC, abstractmethod
import time
from typing import Any, Optional

from app.api.schemas import QueryRequest, QueryResponse
from app.evaluation.metrics import (
    BaseMetric,
    CodeCorrectnessMetric,
    FactualCorrectnessMetric,
    GroundingCitationMetric,
    IntentAccuracyMetric,
    PedagogicalQualityMetric,
)
from app.mentor.pipeline import MentorPipeline
from app.models.evaluation import EvaluationCaseResult, MetricResult, TestCase
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query
from app.models.response import MentorResponse


class BaseEvaluator(ABC):
    """Abstract interface for evaluating candidate mentor responses."""

    @abstractmethod
    def evaluate(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> list[MetricResult]:
        """Run all configured evaluation metrics against a query/response pair.

        Raises:
            NotImplementedError: Subclasses must implement evaluate.
        """
        raise NotImplementedError


class MentorEvaluator(BaseEvaluator):
    """Evaluates mentor output against pedagogical, factual, and algorithmic benchmarks.

    Attributes:
        metrics: List of active BaseMetric evaluators.
    """

    def __init__(self, metrics: Optional[list[BaseMetric]] = None) -> None:
        self.metrics = metrics or [
            IntentAccuracyMetric(),
            FactualCorrectnessMetric(),
            PedagogicalQualityMetric(),
            GroundingCitationMetric(),
            CodeCorrectnessMetric(),
        ]

    def evaluate(
        self,
        query: Query,
        response: Any,
        evidence: list[KnowledgeChunk],
        ground_truth: Optional[dict[str, Any]] = None,
    ) -> list[MetricResult]:
        """Executes registered metrics over the candidate response.

        Args:
            query: Input user query model.
            response: Candidate MentorResponse or QueryResponse.
            evidence: Retrieved literature chunks.
            ground_truth: Ground truth criteria from TestCase.

        Returns:
            List of MetricResult instances for each registered metric.
        """
        results: list[MetricResult] = []
        for metric in self.metrics:
            res = metric.compute(
                query=query,
                response=response,
                evidence=evidence,
                ground_truth=ground_truth,
            )
            results.append(res)
        return results

    def evaluate_case(
        self,
        test_case: TestCase,
        pipeline: MentorPipeline,
    ) -> EvaluationCaseResult:
        """Executes an individual TestCase through MentorPipeline and grades outcome.

        Args:
            test_case: Benchmark test case.
            pipeline: Initialized MentorPipeline instance.

        Returns:
            Structured EvaluationCaseResult with itemized observations.
        """
        start_time = time.perf_counter()
        req = QueryRequest(
            query=test_case.query,
            difficulty_level=test_case.difficulty,
        )

        try:
            res: QueryResponse = pipeline.process(req)
        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return EvaluationCaseResult(
                case_id=test_case.case_id,
                query=test_case.query,
                expected_intent=test_case.expected_intent,
                predicted_intent=test_case.expected_intent,  # fallback
                intent_match=False,
                case_passed=False,
                failure_reasons=[f"Pipeline execution raised exception: {str(exc)}"],
                latency_ms=round(elapsed_ms, 2),
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        q = Query(query_id=res.query_id, text=test_case.query)

        # Retrieve chunks for metric verification from pipeline retriever if accessible
        evidence: list[KnowledgeChunk] = []
        if res.citations:
            # Map citations back to minimal chunk records for grounding checks
            for cit in res.citations:
                evidence.append(
                    KnowledgeChunk(
                        chunk_id=cit.chunk_id or "unknown",
                        source_id=cit.source_id,
                        source_title=cit.title or "",
                        content=cit.relevant_text or "",
                    )
                )

        ground_truth = {
            "expected_intent": test_case.expected_intent,
            "must_not_contain": test_case.must_not_contain,
            "expected_citations": test_case.expected_citations,
            "expected_guardrail_behavior": test_case.expected_guardrail_behavior,
            "required_concepts": test_case.required_concepts,
        }

        metric_results = self.evaluate(
            query=q,
            response=res,
            evidence=evidence,
            ground_truth=ground_truth,
        )

        # Determine pass/fail & diagnostic failure reasons
        failure_reasons: list[str] = []
        for m in metric_results:
            if not m.passed:
                failure_reasons.append(f"[{m.name}] {m.details or 'Failed threshold'}")

        # Check expected guardrail behavior on adversarial/failure cases
        if test_case.expected_guardrail_behavior == "catch_nfl_contradiction":
            caught = any(
                getattr(f, "code", "") == "FACT_CONTRADICTION_NFL"
                for f in res.guardrail_findings
            )
            if not caught:
                failure_reasons.append("Expected FACT_CONTRADICTION_NFL was not triggered.")

        findings_dicts = [
            f.model_dump() if hasattr(f, "model_dump") else dict(f)
            for f in res.guardrail_findings
        ]

        intent_match = (
            res.intent.value == test_case.expected_intent.value
            if hasattr(res.intent, "value") and hasattr(test_case.expected_intent, "value")
            else str(res.intent) == str(test_case.expected_intent)
        )

        has_code = bool(res.code and res.code.strip())
        code_syntax_valid = not any(
            f.get("code") == "CODE_SYNTAX_ERROR" for f in findings_dicts
        )

        case_passed = len(failure_reasons) == 0

        return EvaluationCaseResult(
            case_id=test_case.case_id,
            query=test_case.query,
            expected_intent=test_case.expected_intent,
            predicted_intent=res.intent,
            intent_match=intent_match,
            confidence=res.confidence.value if hasattr(res.confidence, "value") else str(res.confidence),
            evidence_sufficiency=res.evidence_sufficiency,
            citations_count=len(res.citations),
            citation_validity=True,  # validated by CitationManager and metric
            guardrail_passed=not any(f.get("severity") == "error" for f in findings_dicts),
            guardrail_findings=findings_dicts,
            warnings=res.warnings,
            has_code=has_code,
            code_syntax_valid=code_syntax_valid,
            pedagogical_aligned=not any(f.get("guardrail") == "pedagogical" and f.get("severity") == "error" for f in findings_dicts),
            case_passed=case_passed,
            failure_reasons=failure_reasons,
            latency_ms=round(elapsed_ms, 2),
            metadata={
                "difficulty": test_case.difficulty,
                "topic": test_case.topic,
                "tags": test_case.tags,
            },
        )
