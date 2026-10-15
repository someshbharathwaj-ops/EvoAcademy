"""Integration tests for guardrail suite execution within MentorPipeline."""

import pytest

from app.api.schemas import ConfidenceLevel, QueryRequest, QueryResponse
from app.guardrails import (
    CodeGuardrail,
    FactualGuardrail,
    GuardrailSeverity,
    PedagogicalGuardrail,
)
from app.knowledge.evidence_assessor import EvidenceAssessor, EvidenceSufficiency
from app.knowledge.retriever import BaseRetriever
from app.mentor.generator import (
    BaseResponseGenerator,
    DeterministicMockResponseGenerator,
    GeneratedContent,
)
from app.mentor.pipeline import MentorPipeline
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType
from app.models.response import ResponseSection


class FakeRetriever(BaseRetriever):
    def __init__(self, chunks: list[KnowledgeChunk]) -> None:
        self.chunks = chunks

    def retrieve(self, query: str, top_k: int = 5, filters=None) -> list[KnowledgeChunk]:
        return self.chunks[:top_k]


class CustomMockGenerator(BaseResponseGenerator):
    """Generator allowing tests to inject specific responses (e.g., bad syntax or unsolicited code)."""

    def __init__(self, content: GeneratedContent) -> None:
        self.content = content

    def generate(self, **kwargs) -> GeneratedContent:
        return self.content


def test_pipeline_all_guardrails_passing() -> None:
    """Ensure standard pipeline execution passes all guardrails and returns clean QueryResponse."""
    pipeline = MentorPipeline(
        retriever=FakeRetriever([
            KnowledgeChunk(
                chunk_id="chk-1",
                source_id="src-1",
                source_title="DE Foundations",
                content="Differential evolution performs mutation via difference vectors and crossover to create trial vectors in continuous parameter spaces.",
                metadata={"similarity_score": 0.92},
            )
        ])
    )
    req = QueryRequest(query="What is Differential Evolution?")
    res = pipeline.process(req)

    assert isinstance(res, QueryResponse)
    assert res.intent == IntentType.WHAT_IS
    assert len(res.citations) >= 1
    # Check guardrail findings
    assert isinstance(res.guardrail_findings, list)
    # No error-level findings
    assert not any(f.severity == GuardrailSeverity.ERROR for f in res.guardrail_findings)


def test_pipeline_catches_pedagogical_unsolicited_code() -> None:
    """Ensure pipeline catches unsolicited code generated for WHAT_IS intent."""
    faulty_content = GeneratedContent(
        answer="A genetic algorithm is an optimization technique.\n```python\ndef run_ga(): pass\n```",
        sections=[],
        guidance=[],
        code="def run_ga(): pass",
        warnings=[],
        is_mock=True,
    )
    pipeline = MentorPipeline(
        retriever=FakeRetriever([]),
        generator=CustomMockGenerator(faulty_content),
    )
    req = QueryRequest(query="What is a genetic algorithm?")
    res = pipeline.process(req)

    assert any(f.code == "PED_UNSOLICITED_CODE" for f in res.guardrail_findings)
    assert any("[ERROR - PEDAGOGICAL]" in w for w in res.warnings)


def test_pipeline_catches_invalid_python_syntax() -> None:
    """Ensure pipeline catches syntax errors in generated code blocks."""
    broken_code_content = GeneratedContent(
        answer="Here is the crossover logic.",
        sections=[],
        guidance=[],
        code="def broken_crossover(a, b\n    return a",  # missing parenthesis and colon
        warnings=[],
        is_mock=True,
    )
    pipeline = MentorPipeline(
        retriever=FakeRetriever([]),
        generator=CustomMockGenerator(broken_code_content),
    )
    req = QueryRequest(query="How do I implement crossover?")
    res = pipeline.process(req)

    assert any(f.code == "CODE_SYNTAX_ERROR" for f in res.guardrail_findings)
    assert any("[ERROR - CODE]" in w for w in res.warnings)


def test_pipeline_catches_factual_nfl_contradiction() -> None:
    """Ensure pipeline catches explicit No Free Lunch theorem contradiction."""
    nfl_violating_content = GeneratedContent(
        answer="Genetic Algorithms are universally superior to all other algorithms across all domains.",
        sections=[],
        guidance=[],
        code=None,
        warnings=[],
        is_mock=True,
    )
    pipeline = MentorPipeline(
        retriever=FakeRetriever([]),
        generator=CustomMockGenerator(nfl_violating_content),
    )
    req = QueryRequest(query="What is a genetic algorithm?")
    res = pipeline.process(req)

    assert any(f.code == "FACT_CONTRADICTION_NFL" for f in res.guardrail_findings)
    assert any("[ERROR - FACTUAL]" in w for w in res.warnings)


def test_pipeline_handles_guardrail_execution_error_gracefully() -> None:
    """Ensure unexpected exception inside a guardrail does not crash the pipeline."""
    class CrashingGuardrail(FactualGuardrail):
        def validate(self, *args, **kwargs):
            raise RuntimeError("Simulated guardrail infrastructure crash")

    pipeline = MentorPipeline(
        retriever=FakeRetriever([]),
        factual_guardrail=CrashingGuardrail(),
    )
    req = QueryRequest(query="What is mutation?")
    res = pipeline.process(req)

    # Pipeline still returns valid QueryResponse without crashing
    assert isinstance(res, QueryResponse)
    assert any(f.code == "GUARDRAIL_EXECUTION_FAILURE" for f in res.guardrail_findings)


def test_pipeline_preserves_citation_provenance_with_guardrails() -> None:
    """Ensure citation provenance remains intact after guardrail execution."""
    chunk = KnowledgeChunk(
        chunk_id="chunk-cma-es-01",
        source_id="src-hansen-2001",
        source_title="The CMA Evolution Strategy: A Tutorial",
        content="CMA-ES updates covariance matrix using successful mutation steps across successive generations to learn the metric tensor.",
        section_path=["CMA-ES", "Covariance Update"],
        metadata={"similarity_score": 0.88},
    )
    pipeline = MentorPipeline(retriever=FakeRetriever([chunk]))
    req = QueryRequest(query="What is CMA-ES?")
    res = pipeline.process(req)

    assert len(res.citations) == 1
    cit = res.citations[0]
    assert cit.chunk_id == "chunk-cma-es-01"
    assert cit.source_id == "src-hansen-2001"
    assert cit.title == "The CMA Evolution Strategy: A Tutorial"
    assert cit.section == "CMA-ES > Covariance Update"
    assert cit.relevance_score == 0.88
