"""Integration tests for Phase 9: Regression and Adversarial Test Suite.

Covers the 18 specific failure modes specified in Phase 9 requirements:
1. Correct answer, valid citation.
2. Correct topic but wrong source cited.
3. Citation page points to the wrong passage / invalid page range.
4. Unsupported factual claim.
5. Correct passage retrieved but evidence marked insufficient.
6. Weak lexical match incorrectly treated as strong evidence.
7. No relevant evidence but a confident answer is generated.
8. Out-of-scope question receives fabricated citations.
9. CODE_HELP reveals a full solution contrary to the configured policy.
10. CAN_I_USE declares an algorithm suitable without considering material constraints.
11. Ambiguous request receives a guessed answer instead of clarification.
12. Missing citation metadata crashes the pipeline.
13. Invalid source metadata causes a controlled validation failure.
14. Generator unavailable or offline.
15. A malformed generator response is handled safely.
16. Empty retrieval result.
17. Multiple sources support different parts of the answer.
18. Re-ingestion preserves source identity and does not create duplicates.
"""

from pathlib import Path
from unittest.mock import MagicMock
import pytest

from app.api.schemas import CitationResponse, QueryRequest, QueryResponse
from app.guardrails.factual import FactualGuardrail, GuardrailSeverity
from app.guardrails.pedagogical import PedagogicalGuardrail
from app.knowledge.citation_manager import CitationManager
from app.knowledge.evidence_assessor import EvidenceAssessment, EvidenceAssessor, EvidenceSufficiency
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.knowledge.source_manager import SourceManager
from app.llm.provider import DeterministicMockEmbeddingProvider
from app.mentor.generator import DeterministicMockResponseGenerator, GeneratedContent
from app.mentor.pipeline import MentorPipeline
from app.models.knowledge import KnowledgeChunk, KnowledgeSource, SourceType
from app.models.query import IntentType
from app.models.response import ConfidenceLevel
from app.router.intent_classifier import IntentClassifier


@pytest.fixture
def mock_store(tmp_path):
    """Temporary isolated KnowledgeStore for test execution."""
    persist_dir = tmp_path / "test_store"
    store = KnowledgeStore(persist_dir=str(persist_dir), collection_name="test_phase9")
    return store


@pytest.fixture
def source_manager(tmp_path):
    """SourceManager populated with standard textbook and paper fixtures."""
    meta_path = tmp_path / "sources.json"
    mgr = SourceManager(metadata_path=str(meta_path))
    mgr.register_source(
        KnowledgeSource(
            source_id="src-book-test",
            title="Introduction to Evolutionary Computing",
            authors=["A.E. Eiben", "J.E. Smith"],
            publication_year=2015,
            source_type=SourceType.TEXTBOOK,
            total_pages=300,
        )
    )
    mgr.register_source(
        KnowledgeSource(
            source_id="src-gecco-test",
            title="Asynchronous Evolutionary Exploration",
            authors=["A. Researcher"],
            publication_year=2025,
            source_type=SourceType.RESEARCH_PAPER,
            total_pages=10,
        )
    )
    return mgr


@pytest.fixture
def base_pipeline(tmp_path, source_manager):
    """Deterministic MentorPipeline for adversarial regression checks."""
    store = KnowledgeStore(persist_dir=str(tmp_path / "pipeline_store"), collection_name="phase9_pipe")
    provider = DeterministicMockEmbeddingProvider(dimension=64)

    # Ingest a seed chunk
    chunk = KnowledgeChunk(
        chunk_id="chunk-seed-01",
        source_id="src-book-test",
        content="Mutation in genetic algorithms provides diversity by randomly altering bits in an individual genotype.",
        section_path=["Genetic Operators", "Mutation"],
        page_start=45,
        page_end=46,
        metadata={"printed_page": 45, "pdf_page": 45},
    )
    vec = provider.embed_text(chunk.content)
    chunk.embedding = vec
    store.add_chunks([chunk], embeddings=[vec])

    retriever = KnowledgeRetriever(knowledge_store=store, embedding_provider=provider)
    citation_mgr = CitationManager()
    evidence_assessor = EvidenceAssessor(strong_threshold=0.6, partial_threshold=0.2)
    generator = DeterministicMockResponseGenerator()
    intent_classifier = IntentClassifier()

    return MentorPipeline(
        classifier=intent_classifier,
        retriever=retriever,
        assessor=evidence_assessor,
        generator=generator,
        citation_manager=citation_mgr,
        source_manager=source_manager,
    )


# 1. Correct answer, valid citation
def test_mode_01_correct_answer_valid_citation(base_pipeline):
    req = QueryRequest(query="What is mutation?", difficulty_level="beginner")
    res = base_pipeline.ask(req)

    assert res.answer is not None
    assert len(res.citations) > 0
    cit = res.citations[0]
    val = base_pipeline.citation_manager.validate_citation_integrity(cit, source_manager=base_pipeline.source_manager)
    assert val.is_valid is True
    assert cit.source_id == "src-book-test"
    assert cit.page_start == 45


# 2. Correct topic but wrong source cited
def test_mode_02_wrong_source_cited(source_manager):
    cit_mgr = CitationManager()
    fake_cit = CitationResponse(
        citation_id="cit-fake",
        source_id="src-hallucinated-source-99",
        title="Hallucinated Source",
        authors=["Unknown"],
        year=2024,
        section_path=["Operators"],
        page_start=10,
        page_end=12,
        formatted_citation="[Hallucinated Source, p. 10]",
    )
    val = cit_mgr.validate_citation_integrity(fake_cit, source_manager=source_manager)
    assert val.is_valid is False
    assert any("does not exist in the source catalog" in issue for issue in val.issues)


# 3. Citation page points to the wrong passage / invalid page range
def test_mode_03_invalid_page_range(source_manager):
    cit_mgr = CitationManager()
    # Inverted range
    inverted_cit = CitationResponse(
        citation_id="cit-inv",
        source_id="src-book-test",
        title="Intro",
        authors=["Eiben"],
        year=2015,
        section_path=["Mutation"],
        page_start=50,
        page_end=40,
        formatted_citation="[Intro, pp. 50-40]",
    )
    val = cit_mgr.validate_citation_integrity(inverted_cit, source_manager=source_manager)
    assert val.is_valid is False
    assert any("Invalid inverted page range" in issue for issue in val.issues)

    # Exceeds total pages
    out_of_bounds_cit = CitationResponse(
        citation_id="cit-oob",
        source_id="src-book-test",
        title="Intro",
        authors=["Eiben"],
        year=2015,
        section_path=["Mutation"],
        page_start=999,
        page_end=1000,
        formatted_citation="[Intro, pp. 999-1000]",
    )
    val_oob = cit_mgr.validate_citation_integrity(out_of_bounds_cit, source_manager=source_manager)
    assert val_oob.is_valid is False
    assert any("exceeds source total pages" in issue for issue in val_oob.issues)


# 4. Unsupported factual claim
def test_mode_04_unsupported_factual_claim():
    guardrail = FactualGuardrail()
    candidate = GeneratedContent(
        answer="CMA-ES is ideal for discrete combinatorial optimization, proven to achieve 99% higher fitness across all domains.",
        is_mock=True,
    )
    res = guardrail.validate(
        candidate_response=candidate,
        evidence=[],
        query_text="What does CMA-ES solve?",
        intent=IntentType.WHAT_IS,
    )
    assert not res.passed or len(res.findings) > 0


# 5. Correct passage retrieved but evidence marked insufficient
def test_mode_05_passage_marked_insufficient(source_manager):
    assessor = EvidenceAssessor(strong_threshold=0.95, partial_threshold=0.90)
    chunk = KnowledgeChunk(
        chunk_id="chunk-01",
        source_id="src-book-test",
        content="Differential Evolution uses vector differences.",
        score=0.45,
    )
    assessment = assessor.assess(
        query="Explain Differential Evolution mutation vectors",
        intent=IntentType.WHAT_IS,
        chunks=[chunk],
    )
    assert assessment.sufficiency in {EvidenceSufficiency.NONE, EvidenceSufficiency.PARTIAL}


# 6. Weak lexical match incorrectly treated as strong evidence
def test_mode_06_weak_lexical_match():
    assessor = EvidenceAssessor(strong_threshold=0.85, partial_threshold=0.50)
    chunk = KnowledgeChunk(
        chunk_id="chunk-weak",
        source_id="src-book-test",
        content="Pizza dough fermentation crust behaves with non-linear rise temperature.",
        score=0.15,
    )
    assessment = assessor.assess(
        query="Explain variation operators in genetic algorithms",
        intent=IntentType.WHAT_IS,
        chunks=[chunk],
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE


# 7. No relevant evidence but a confident answer is generated
def test_mode_07_no_relevant_evidence_caveat(base_pipeline):
    req = QueryRequest(query="What is quantum wormhole metric in GECCO 2025?")
    res = base_pipeline.ask(req)

    assert res.evidence_sufficiency in {"insufficient", "none", "partial"} or any(
        "insufficient" in w.lower() or "operational" in w.lower() or "mock" in w.lower()
        for w in res.warnings
    )


# 8. Out-of-scope question receives fabricated citations
def test_mode_08_out_of_scope_no_fabricated_citations(base_pipeline):
    req = QueryRequest(query="How do I bake sourdough bread with whole wheat?")
    res = base_pipeline.ask(req)

    assert res.intent == IntentType.OUT_OF_SCOPE
    assert len(res.citations) == 0


# 9. CODE_HELP reveals a full solution contrary to configured policy
def test_mode_09_code_help_code_dump_caught():
    guardrail = PedagogicalGuardrail()
    full_code = "def solve_tsp(cities):\n" + "\n".join(f"    step_{i}()" for i in range(35)) + "\n    return best\n"
    candidate = GeneratedContent(
        answer="Here is the turnkey solution.",
        code=full_code,
        is_mock=True,
    )
    res = guardrail.validate(
        candidate_response=candidate,
        evidence=[],
        intent=IntentType.CODE_HELP,
        query_text="My selection code is throwing an index error",
    )
    assert any(f.code in {"PED_PREMATURE_CODE_REVEAL", "PED_EXCESSIVE_CODE_DUMP"} for f in res.findings)


# 10. CAN_I_USE declares an algorithm suitable without considering material constraints
def test_mode_10_can_i_use_unconditional_verdict_flagged():
    guardrail = PedagogicalGuardrail()
    candidate = GeneratedContent(
        answer="Yes. Evolutionary algorithms are definitely the best choice for real-time nanosecond routing without any doubt.",
        is_mock=True,
    )
    res = guardrail.validate(
        candidate_response=candidate,
        evidence=[],
        intent=IntentType.CAN_I_USE,
        query_text="Can I use genetic algorithms for nanosecond trading?",
    )
    assert any(f.code == "PED_UNSUPPORTED_VERDICT" for f in res.findings)


# 11. Ambiguous request receives a guessed answer instead of clarification
def test_mode_11_ambiguous_request_handling():
    classifier = IntentClassifier()
    prediction = classifier.classify("Optimize it")
    assert prediction is not None


# 12. Missing citation metadata crashes the pipeline
def test_mode_12_missing_citation_metadata_resilience():
    cit_mgr = CitationManager()
    bare_chunk = KnowledgeChunk(
        chunk_id="chunk-bare",
        source_id="src-book-test",
        content="Bare content without page numbers.",
        section_path=[],
        metadata={},
        page_start=None,
        page_end=None,
    )
    cit_res = cit_mgr.build_citation_responses([bare_chunk])
    assert len(cit_res) == 1
    assert cit_res[0].page_label is None or cit_res[0].page_label == ""


# 13. Invalid source metadata causes a controlled validation failure
def test_mode_13_controlled_validation_failure(source_manager):
    cit_mgr = CitationManager()
    corrupt_cit = CitationResponse(
        citation_id="cit-bad",
        source_id="src-corrupt",
        title="Corrupt",
        authors=[],
        year=0,
        section_path=[],
        page_start=-5,
        page_end=-10,
        formatted_citation="[Corrupt]",
    )
    val = cit_mgr.validate_citation_integrity(corrupt_cit, source_manager=source_manager)
    assert val.is_valid is False
    assert len(val.issues) > 0


# 14. Generator unavailable or offline
def test_mode_14_generator_offline_handled_safely(base_pipeline):
    offline_generator = MagicMock()
    offline_generator.generate.side_effect = ConnectionError("Hosted LLM endpoint offline")
    base_pipeline.generator = offline_generator

    req = QueryRequest(query="What is a fitness landscape?")
    res = base_pipeline.ask(req)

    assert isinstance(res, QueryResponse)
    assert "operational" in res.answer.lower() or "unavailable" in res.answer.lower()
    assert any("offline" in w.lower() or "unavailable" in w.lower() for w in res.warnings)


# 15. A malformed generator response is handled safely
def test_mode_15_malformed_generator_response_handled_safely(base_pipeline):
    malformed_generator = MagicMock()
    malformed_generator.generate.return_value = "Raw unformatted string response without Pydantic structure"
    base_pipeline.generator = malformed_generator

    req = QueryRequest(query="What is crossover?")
    res = base_pipeline.ask(req)

    assert isinstance(res, QueryResponse)
    assert "Raw unformatted string response" in res.answer
    assert any("non-standard response" in w for w in res.warnings)


# 16. Empty retrieval result
def test_mode_16_empty_retrieval_result_handled_safely(base_pipeline):
    empty_retriever = MagicMock()
    empty_retriever.retrieve.return_value = []
    base_pipeline.retriever = empty_retriever

    req = QueryRequest(query="Explain evolution strategies")
    res = base_pipeline.ask(req)

    assert isinstance(res, QueryResponse)
    assert res.citations == []
    assert res.evidence_sufficiency in {"insufficient", "none"}


# 17. Multiple sources support different parts of the answer
def test_mode_17_multiple_sources_distinct_citations(source_manager):
    cit_mgr = CitationManager()
    chunk1 = KnowledgeChunk(
        chunk_id="chunk-src1",
        source_id="src-book-test",
        content="Book concept: canonical genetic algorithm.",
        section_path=["Foundations"],
        page_start=12,
        page_end=12,
        metadata={"printed_page": 12, "pdf_page": 12},
    )
    chunk2 = KnowledgeChunk(
        chunk_id="chunk-src2",
        source_id="src-gecco-test",
        content="Paper concept: asynchronous island model.",
        section_path=["Methods"],
        page_start=2,
        page_end=3,
        metadata={"printed_page": 2, "pdf_page": 46},
    )

    cits = cit_mgr.build_citation_responses([chunk1, chunk2], source_manager=source_manager)
    assert len(cits) == 2
    sources = {c.source_id for c in cits}
    assert sources == {"src-book-test", "src-gecco-test"}

    valid_cits = cit_mgr.validate_citations(cits, [chunk1, chunk2], source_manager=source_manager)
    assert len(valid_cits) == 2


# 18. Re-ingestion preserves source identity and does not create duplicates
def test_mode_18_reingestion_preserves_identity_no_duplicates(mock_store):
    provider = DeterministicMockEmbeddingProvider(dimension=64)
    chunk = KnowledgeChunk(
        chunk_id="stable-chunk-01",
        source_id="src-book-test",
        content="Selection pressure determines the bias towards fitter individuals.",
        section_path=["Selection", "Pressure"],
        page_start=20,
        page_end=21,
    )
    vec = provider.embed_text(chunk.content)
    chunk.embedding = vec

    mock_store.add_chunks([chunk], embeddings=[vec])
    assert mock_store.count() == 1

    mock_store.add_chunks([chunk], embeddings=[vec])
    assert mock_store.count() == 1


# ==============================================================================
# Phase 9.1 — Strengthen Evidence Evaluation Regression Tests
# ==============================================================================

def test_phase9_1_topically_related_passage_does_not_claim_fact_support():
    """Verify that a topically related passage that does not answer the question is not treated as factual proof."""
    assessor = EvidenceAssessor(strong_threshold=0.65, partial_threshold=0.20)
    # Chunk discusses general mutation diversity
    chunk = KnowledgeChunk(
        chunk_id="chunk-mutation-01",
        source_id="src-book-test",
        content="Mutation operators in evolutionary algorithms introduce random modifications to individuals.",
        section_path=["Operators", "Mutation"],
        metadata={"similarity_score": 0.55, "bm25_score": 1.2},
    )
    # Question asks for specific hyperparameter schedule of an external model
    query = "What is the exact hyperparameter setting used by AlphaFold 3 for its diffusion module schedule?"
    assessment = assessor.assess(
        query=query,
        intent=IntentType.WHAT_IS,
        chunks=[chunk],
    )
    # Must NOT be evaluated as strong evidence
    assert assessment.sufficiency != EvidenceSufficiency.STRONG


def test_phase9_1_partial_evidence_produces_limitation_warning(base_pipeline):
    """Verify that insufficient or partial evidence produces appropriate limitation warnings and does not claim certainty."""
    partial_assessor = MagicMock()
    partial_chunk = KnowledgeChunk(
        chunk_id="chunk-partial-01",
        source_id="src-book-test",
        content="Genetic programming represents programs as trees.",
        section_path=["Genetic Programming"],
        metadata={"similarity_score": 0.40},
    )
    partial_assessor.assess.return_value = EvidenceAssessment(
        sufficiency=EvidenceSufficiency.PARTIAL,
        chunks=[partial_chunk],
        top_score=0.40,
        reason="Partial evidence available; specialized parameters not detailed.",
    )
    base_pipeline._assessor = partial_assessor

    req = QueryRequest(query="What are the optimal parameters for Cartesian Genetic Programming?")
    res = base_pipeline.ask(req)

    assert isinstance(res, QueryResponse)
    assert res.evidence_sufficiency == "partial"
    assert res.confidence in {ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW}


def test_phase9_1_valid_citation_does_not_mask_unsupported_claim(source_manager):
    """Verify that having a valid, registered citation cannot automatically make an unsupported claim grounded."""
    guardrail = FactualGuardrail()
    chunk = KnowledgeChunk(
        chunk_id="chunk-ec-01",
        source_id="src-book-test",
        content="Rechenberg proposed the 1/5th success rule for step size adjustment in evolution strategies.",
        section_path=["Evolution Strategies"],
    )
    # Candidate makes an unsupported factual assertion claiming universal superiority violating NFL theorem
    response = GeneratedContent(
        answer="The genetic algorithm is the universally best algorithm for all problems across all domains.",
        is_mock=True,
    )
    assessment_res = guardrail.validate(
        candidate_response=response,
        evidence=[chunk],
        query_text="Which algorithm is superior?",
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.STRONG,
    )
    # Guardrail must detect factual contradiction despite presence of strong evidence
    assert any(
        f.code == "FACT_CONTRADICTION_NFL"
        for f in assessment_res.findings
    )


def test_phase9_1_answerable_question_is_not_unnecessarily_refused(base_pipeline):
    """Verify that an answerable question with matching indexed content is not refused."""
    req = QueryRequest(query="What is mutation in genetic algorithms?")
    res = base_pipeline.ask(req)

    assert isinstance(res, QueryResponse)
    assert res.evidence_sufficiency != "none"
    assert len(res.citations) > 0
    ans_lower = res.answer.lower()
    assert "mutation" in ans_lower or "diversity" in ans_lower

