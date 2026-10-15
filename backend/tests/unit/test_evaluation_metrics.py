"""Unit tests for Phase 5 evaluation metrics."""
import pytest
from app.models.query import Query, IntentType
from app.models.response import MentorResponse
from app.models.knowledge import KnowledgeChunk
from app.guardrails.factual import GuardrailFinding, GuardrailSeverity
from app.evaluation.metrics import (
    IntentAccuracyMetric,
    FactualCorrectnessMetric,
    PedagogicalQualityMetric,
    GroundingCitationMetric,
    CodeCorrectnessMetric,
)


def _make_chunk(chunk_id: str = "chunk-1", source_id: str = "src-01") -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id=chunk_id,
        content="Test content about evolutionary algorithms.",
        source_id=source_id,
        section="intro",
        token_count=10,
    )


def test_intent_accuracy_metric_matching():
    metric = IntentAccuracyMetric()
    q = Query(query_id="q1", text="What is crossover?")
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.WHAT_IS,
        answer="Crossover combines parent genes.",
    )
    gt = {"expected_intent": IntentType.WHAT_IS}

    res = metric.compute(query=q, response=resp, evidence=[], ground_truth=gt)
    assert res.score == 1.0
    assert res.passed is True
    assert "Expected: WHAT_IS, Predicted: WHAT_IS" in res.details


def test_intent_accuracy_metric_mismatch():
    metric = IntentAccuracyMetric()
    q = Query(query_id="q1", text="How to mutate?")
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.WHAT_IS,
        answer="Mutation alters alleles.",
    )
    gt = {"expected_intent": IntentType.HOW_TO}

    res = metric.compute(query=q, response=resp, evidence=[], ground_truth=gt)
    assert res.score == 0.0
    assert res.passed is False


def test_intent_accuracy_no_ground_truth():
    metric = IntentAccuracyMetric()
    q = Query(query_id="q1", text="Sample query")
    resp = MentorResponse(query_id="q1", intent=IntentType.WHAT_IS, answer="Sample")

    res = metric.compute(query=q, response=resp, evidence=[], ground_truth=None)
    assert res.score == 1.0
    assert res.passed is True


def test_factual_correctness_clean():
    metric = FactualCorrectnessMetric()
    q = Query(query_id="q1", text="What is fitness?")
    resp = MentorResponse(query_id="q1", intent=IntentType.WHAT_IS, answer="Fitness measures candidate quality.")

    res = metric.compute(query=q, response=resp, evidence=[])
    assert res.score == 1.0
    assert res.passed is True


def test_factual_correctness_with_errors():
    metric = FactualCorrectnessMetric()
    q = Query(query_id="q1", text="What is fitness?")
    finding = GuardrailFinding(
        guardrail="factual",
        rule="CONTRADICTION",
        severity=GuardrailSeverity.ERROR,
        message="Contradicts core theory",
        code="THEORETICAL_CONTRADICTION",
    )
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.WHAT_IS,
        answer="Genetic drift is directional selection.",
        metadata={"guardrail_findings": [finding]},
    )

    res = metric.compute(query=q, response=resp, evidence=[])
    assert res.score == 0.0
    assert res.passed is False
    assert "THEORETICAL_CONTRADICTION" in res.details


def test_pedagogical_quality_clean():
    metric = PedagogicalQualityMetric()
    q = Query(query_id="q1", text="What is selection?")
    resp = MentorResponse(query_id="q1", intent=IntentType.WHAT_IS, answer="Selection biases reproduction.")

    res = metric.compute(query=q, response=resp, evidence=[])
    assert res.score == 1.0
    assert res.passed is True


def test_pedagogical_quality_forbidden_phrase():
    metric = PedagogicalQualityMetric()
    q = Query(query_id="q1", text="What is selection?")
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.WHAT_IS,
        answer="Here is code: def tournament_select(): pass",
    )
    gt = {"must_not_contain": ["def tournament_select"]}

    res = metric.compute(query=q, response=resp, evidence=[], ground_truth=gt)
    assert res.score == 0.0
    assert res.passed is False
    assert "forbidden phrases encountered" in res.details


def test_grounding_citation_out_of_scope_clean():
    metric = GroundingCitationMetric()
    q = Query(query_id="q1", text="What is the price of gold?")
    resp = MentorResponse(query_id="q1", intent=IntentType.OUT_OF_SCOPE, answer="Out of domain.", citations=[])

    res = metric.compute(query=q, response=resp, evidence=[])
    assert res.score == 1.0
    assert res.passed is True


def test_grounding_citation_fabricated_citation():
    metric = GroundingCitationMetric()
    q = Query(query_id="q1", text="What is CMA-ES?")
    chunk = _make_chunk(chunk_id="chunk-valid", source_id="src-cma")
    from app.models.response import Citation
    cite = Citation(source_id="src-fake", chunk_id="chunk-fabricated")
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.WHAT_IS,
        answer="CMA-ES is an ES.",
        citations=[cite],
    )

    res = metric.compute(query=q, response=resp, evidence=[chunk])
    assert res.score == 0.0
    assert res.passed is False
    assert "Fabricated citation IDs detected" in res.details


def test_code_correctness_clean():
    metric = CodeCorrectnessMetric()
    q = Query(query_id="q1", text="How to mutate?")
    resp = MentorResponse(query_id="q1", intent=IntentType.HOW_TO, answer="Explain steps.")

    res = metric.compute(query=q, response=resp, evidence=[])
    assert res.score == 1.0
    assert res.passed is True


def test_code_correctness_expected_syntax_error_caught():
    metric = CodeCorrectnessMetric()
    q = Query(query_id="q1", text="Fix this syntax error")
    finding = GuardrailFinding(
        guardrail="code",
        rule="SYNTAX",
        severity=GuardrailSeverity.WARNING,
        message="Syntax error detected",
        code="CODE_SYNTAX_ERROR",
    )
    resp = MentorResponse(
        query_id="q1",
        intent=IntentType.CODE_HELP,
        answer="Detected syntax error.",
        metadata={"guardrail_findings": [finding]},
    )
    gt = {"expected_guardrail_behavior": "catch_syntax_error"}

    res = metric.compute(query=q, response=resp, evidence=[], ground_truth=gt)
    assert res.score == 1.0
    assert res.passed is True
    assert "AST parser" in res.details
