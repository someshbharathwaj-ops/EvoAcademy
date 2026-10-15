"""Unit tests for FactualGuardrail."""

import pytest

from app.guardrails.factual import (
    FactualGuardrail,
    GuardrailSeverity,
    RecommendedAction,
)
from app.knowledge.evidence_assessor import EvidenceSufficiency
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType
from app.models.response import MentorResponse, ResponseSection


@pytest.fixture
def sample_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk-ga-001",
        source_id="src-mitchell-1996",
        source_title="An Introduction to Genetic Algorithms",
        content="Genetic algorithms use selection, crossover, and mutation to explore fitness landscapes.",
        token_count=80,
    )


def test_factual_guardrail_supported_claim(sample_chunk: KnowledgeChunk) -> None:
    """Ensure accurate response grounded in evidence passes factual validation."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="Genetic algorithms operate by iteratively evolving a population of candidate solutions.",
        intent=IntentType.WHAT_IS,
        sections=[
            ResponseSection(
                title="Definition",
                content="Grounded in literature: chunk-ga-001 discusses selection, crossover, and mutation.",
            )
        ],
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[sample_chunk],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.STRONG,
    )
    assert result.passed is True
    assert len(result.violations) == 0


def test_factual_guardrail_nfl_contradiction() -> None:
    """Ensure claim of universal superiority is caught as an NFL contradiction."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="Genetic Algorithms are universally superior to all other algorithms across all domains.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert result.passed is False
    assert any(f.code == "FACT_CONTRADICTION_NFL" for f in result.findings)
    assert any("No Free Lunch" in v for v in result.violations)


def test_factual_guardrail_cma_es_domain_contradiction() -> None:
    """Ensure claiming CMA-ES is designed for discrete spaces is flagged."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="CMA-ES is ideal for discrete combinatorial optimization problems.",
        intent=IntentType.CAN_I_USE,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.CAN_I_USE,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert result.passed is False
    assert any(f.code == "FACT_CONTRADICTION_CMA_ES_DOMAIN" for f in result.findings)


def test_factual_guardrail_pareto_contradiction() -> None:
    """Ensure claiming Pareto dominance eliminates trade-offs is caught."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="In multi-objective optimization, Pareto dominance eliminates all trade-offs between conflicting goals.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert result.passed is False
    assert any(f.code == "FACT_CONTRADICTION_PARETO_SCALARIZATION" for f in result.findings)


def test_factual_guardrail_unsupported_empirical_claim_without_evidence() -> None:
    """Ensure ungrounded empirical supremacy claims trigger warning or revision."""
    guardrail = FactualGuardrail(strict_mode=False)
    response = MentorResponse(
        answer="This variant is proven to achieve 45% higher fitness than standard tournament selection.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert any(f.code == "FACT_UNSUPPORTED_EMPIRICAL" for f in result.findings)
    finding = next(f for f in result.findings if f.code == "FACT_UNSUPPORTED_EMPIRICAL")
    assert finding.severity == GuardrailSeverity.WARNING


def test_factual_guardrail_partial_evidence_caution(sample_chunk: KnowledgeChunk) -> None:
    """Ensure partial evidence generates informational caution."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="Differential evolution uses difference vectors for mutation.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[sample_chunk],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.PARTIAL,
    )
    assert result.passed is True
    assert any(f.code == "FACT_PARTIAL_EVIDENCE" for f in result.findings)


def test_factual_guardrail_empty_evidence_safe_synthesis() -> None:
    """Ensure empty retrieval with foundational explanation produces caution notice."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="Selection pressure refers to the degree to which better individuals are favored.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert result.passed is True
    assert any(f.code == "FACT_NO_EVIDENCE_SYNTHESIS" for f in result.findings)


def test_factual_guardrail_out_of_scope_bypass() -> None:
    """Ensure out-of-scope queries bypass factual retrieval grounding checks."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="I am an evolutionary computation mentor. How can I assist you with GAs or DE?",
        intent=IntentType.OUT_OF_SCOPE,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.OUT_OF_SCOPE,
        sufficiency=EvidenceSufficiency.NONE,
    )
    assert result.passed is True
    assert any(f.code == "FACT_OUT_OF_SCOPE_BYPASS" for f in result.findings)


def test_factual_guardrail_retrieval_operational_error() -> None:
    """Ensure operational errors are distinguished from ordinary empty results."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="Evolution strategies model candidate solutions as Gaussian distributions.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.NONE,
        operational_error="ChromaDB connection timeout",
    )
    assert result.passed is True
    assert any(f.code == "FACT_RETRIEVAL_ERROR" for f in result.findings)
    error_finding = next(f for f in result.findings if f.code == "FACT_RETRIEVAL_ERROR")
    assert "ChromaDB connection timeout" in error_finding.message


def test_factual_guardrail_invalid_citation_reference(sample_chunk: KnowledgeChunk) -> None:
    """Ensure referencing nonexistent chunk IDs is flagged as an invalid citation."""
    guardrail = FactualGuardrail()
    response = MentorResponse(
        answer="According to chunk-fabricated-999, mutation probability should equal 0.05.",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(
        candidate_response=response,
        evidence=[sample_chunk],
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.STRONG,
    )
    assert result.passed is False
    assert any(f.code == "FACT_INVALID_CITATION_REFERENCE" for f in result.findings)
