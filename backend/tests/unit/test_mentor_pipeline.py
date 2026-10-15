"""Unit tests for integrated MentorPipeline in Phase 3.

Validates end-to-end evidence grounding, teaching contract preservation across intents,
retrieval error handling, citation validation, and pluggable generator substitution.
"""

from typing import Any, Optional
import pytest

from app.api.schemas import ConfidenceLevel, QueryRequest, QueryResponse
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
    """Controlled fake retriever for deterministic testing."""

    def __init__(
        self,
        chunks: Optional[list[KnowledgeChunk]] = None,
        should_fail: bool = False,
    ) -> None:
        self.chunks = chunks or []
        self.should_fail = should_fail
        self.last_query: Optional[str] = None

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        self.last_query = query
        if self.should_fail:
            raise RuntimeError("Database connection timeout during retrieval.")
        return self.chunks[:top_k]


@pytest.fixture
def sample_chunk() -> KnowledgeChunk:
    """Fixture providing a verified evolutionary computation chunk."""
    return KnowledgeChunk(
        chunk_id="chk-ga-01",
        source_id="src-goldberg-1989",
        content=(
            "Selection pressure represents the degree to which better individuals are favored. "
            "Higher selection pressure drives faster convergence but increases premature convergence risk."
        ),
        section="Fundamentals > Selection",
        metadata={"score": 0.85},
    )


def test_what_is_with_retrieved_evidence(sample_chunk: KnowledgeChunk) -> None:
    """Verify WHAT_IS retrieves evidence, assesses STRONG sufficiency, and attaches validated citation."""
    retriever = FakeRetriever(chunks=[sample_chunk])
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="What is selection pressure in genetic algorithms?")
    response = pipeline.process(req)

    assert isinstance(response, QueryResponse)
    assert response.intent == IntentType.WHAT_IS
    assert response.evidence_sufficiency == "strong"
    assert len(response.citations) >= 1
    assert response.citations[0].chunk_id == "chk-ga-01"
    assert response.is_mock is True
    assert any("Definition" in s.title for s in response.sections)
    assert any("Intuition" in s.title for s in response.sections)


def test_what_is_with_empty_retrieval() -> None:
    """Verify empty retrieval yields evidence_sufficiency='none', no citations, and caveat warning."""
    retriever = FakeRetriever(chunks=[])
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="What is epistasis in fitness landscapes?")
    response = pipeline.process(req)

    assert response.intent == IntentType.WHAT_IS
    assert response.evidence_sufficiency == "none"
    assert response.citations == []
    assert any("insufficient direct evidence" in w.lower() for w in response.warnings)


def test_how_to_preserves_teaching_contract(sample_chunk: KnowledgeChunk) -> None:
    """Verify HOW_TO provides ordered procedure, pseudocode/formulation, and follow-up question."""
    retriever = FakeRetriever(chunks=[sample_chunk])
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="How to implement tournament selection in GA?")
    response = pipeline.process(req)

    assert response.intent == IntentType.HOW_TO
    assert response.code is not None
    assert "tournament_selection" in response.code
    assert response.follow_up_question is not None
    assert any("Step 1" in s.title for s in response.sections)
    assert any("Pseudocode" in s.title or "Algorithmic Flow" in s.title for s in response.sections)


def test_can_i_use_evaluates_suitability_and_asks_for_properties(
    sample_chunk: KnowledgeChunk,
) -> None:
    """Verify CAN_I_USE evaluates applicability and asks for missing problem characteristics."""
    retriever = FakeRetriever(chunks=[sample_chunk])
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="Can I use genetic algorithms for discrete scheduling?")
    response = pipeline.process(req)

    assert response.intent == IntentType.CAN_I_USE
    assert response.follow_up_question is not None
    assert any("Verdict" in s.title or "Landscape" in s.title for s in response.sections)
    assert any("Prerequisites" in s.title or "Rationale" in s.title for s in response.sections)
    # Checks that focused questions explore problem properties (dimensionality, constraints, budget)
    assert any("constraint" in g.lower() or "budget" in g.lower() or "evaluation" in g.lower() for g in response.guidance)


def test_code_help_preserves_hint_ladder() -> None:
    """Verify CODE_HELP provides staged diagnostic hints and avoids code execution."""
    pipeline = MentorPipeline(retriever=FakeRetriever(chunks=[]))

    req = QueryRequest(query="Debug my crossover operator, it throws IndexError in population loop")
    response = pipeline.process(req)

    assert response.intent == IntentType.CODE_HELP
    assert any("Operator Integrity" in s.title for s in response.sections)
    assert any("Evaluation" in s.title or "Selection" in s.title for s in response.sections)
    assert response.code is None


def test_out_of_scope_skips_retrieval_and_avoids_citations(sample_chunk: KnowledgeChunk) -> None:
    """Verify OUT_OF_SCOPE query skips retrieval and never attaches evolutionary citations."""
    retriever = FakeRetriever(chunks=[sample_chunk])
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="What is the best recipe for chocolate cake?")
    response = pipeline.process(req)

    assert response.intent == IntentType.OUT_OF_SCOPE
    assert response.evidence_sufficiency == "none"
    assert response.citations == []
    # Retriever should NOT have been called for out of scope query
    assert retriever.last_query is None


def test_retrieval_operational_error_handling() -> None:
    """Verify operational failure is distinguished from empty search and documented in warnings."""
    retriever = FakeRetriever(should_fail=True)
    pipeline = MentorPipeline(retriever=retriever)

    req = QueryRequest(query="What is differential evolution mutation?")
    response = pipeline.process(req)

    assert response.evidence_sufficiency == "none"
    assert response.citations == []
    # An operational warning must be explicitly present
    assert any("operational error" in w.lower() for w in response.warnings)


class CustomTestGenerator(BaseResponseGenerator):
    """Custom response generator to test provider substitution."""

    def generate(
        self,
        query_text: str,
        intent: IntentType,
        evidence: list[KnowledgeChunk],
        sufficiency: EvidenceSufficiency,
        confidence: ConfidenceLevel,
        difficulty_level: Optional[str] = "beginner",
    ) -> GeneratedContent:
        return GeneratedContent(
            answer=f"Custom provider answer for {query_text}",
            sections=[ResponseSection(title="Custom Section", content="Generated by custom engine.")],
            guidance=["Custom guidance step"],
            code="# Custom code stub",
            warnings=["[CUSTOM ENGINE ACTIVE]"],
            follow_up_question="Did this custom response answer your inquiry?",
            is_mock=False,
        )


def test_generator_substitution() -> None:
    """Verify a custom generation provider can be substituted through the interface without rewriting pipeline logic."""
    custom_gen = CustomTestGenerator()
    pipeline = MentorPipeline(
        retriever=FakeRetriever(),
        generator=custom_gen,
    )

    req = QueryRequest(query="What is evolutionary computation?")
    response = pipeline.process(req)

    assert "Custom provider answer" in response.answer
    assert response.is_mock is False
    assert any("[CUSTOM ENGINE ACTIVE]" in w for w in response.warnings)
    assert response.sections[0].title == "Custom Section"
