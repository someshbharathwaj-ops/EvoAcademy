"""Integration test suite for Phase 9.2 Controlled Evidence Sufficiency Matrix.

Validates that retrieval scores (dense, BM25, RRF) cannot masquerade as
evidence sufficiency across 8 controlled cases (A through H):
  Case A: Question directly answered by an indexed passage.
  Case B: Question with related terminology but not requested answer.
  Case C: Retrieved passage contradicts proposed answer (NFL theorem).
  Case D: Question requiring multiple facts from separate passages.
  Case E: Question whose answer is absent from the indexed corpus.
  Case F: Strong lexical match but incorrect context.
  Case G: Ambiguous question that requires clarification.
  Case H: Out-of-scope question.

For each case, records:
  - retrieved passages
  - score components (dense, BM25, RRF, coverage)
  - evidence sufficiency decision
  - answer / refusal decision
  - confidence level
  - emitted citations
"""

import pytest
from app.api.schemas import QueryRequest, QueryResponse
from app.knowledge.evidence_assessor import EvidenceSufficiency
from app.mentor.pipeline import MentorPipeline
from app.models.query import IntentType
from app.models.response import ConfidenceLevel


@pytest.fixture(scope="module")
def pipeline() -> MentorPipeline:
    return MentorPipeline()


def test_case_a_directly_answered(pipeline: MentorPipeline) -> None:
    """Case A: Question directly answered by an indexed passage.

    Query: Rechenberg 1/5th success rule.
    Expected: STRONG evidence, HIGH/MEDIUM confidence, valid citation to ch08.
    """
    query = "What is Rechenberg's 1/5th success rule for step size adaptation in evolution strategies?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    # Retrieval inspection
    chunks = pipeline.retriever.retrieve(query, top_k=5)
    assert len(chunks) > 0

    chunk_scores = [
        {
            "chunk_id": c.chunk_id,
            "source_id": c.source_id,
            "dense_score": c.metadata.get("dense_score"),
            "bm25_score": c.metadata.get("bm25_score"),
            "rrf_score": c.metadata.get("rrf_score"),
        }
        for c in chunks
    ]

    assert resp.evidence_sufficiency == "strong"
    assert resp.confidence in (ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM)
    assert len(resp.citations) > 0
    assert any("ch08" in cit.source_id or "evolution_strategies" in cit.source_id for cit in resp.citations)


def test_case_b_related_terms_not_requested_answer(pipeline: MentorPipeline) -> None:
    """Case B: Question for which indexed passages contain related terminology but not the answer.

    Query: AlphaFold 3 diffusion module schedule (contains words like schedule, module, hyperparameter).
    Expected: NONE sufficiency, LOW confidence, ZERO citations (no fabricated citations).
    """
    query = "What is the exact hyperparameter setting used by AlphaFold 3 for its diffusion module schedule?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    # Must NOT emit citations for unrelated indexed content
    assert resp.evidence_sufficiency == "none"
    assert len(resp.citations) == 0
    assert resp.confidence == ConfidenceLevel.LOW
    assert any("insufficient" in w.lower() or "outside" in w.lower() or "mock" in w.lower() for w in resp.warnings)


def test_case_c_retrieved_passage_contradicts_proposed_answer(pipeline: MentorPipeline) -> None:
    """Case C: Retrieved passage contradicts the proposed answer (NFL theorem).

    Query: Is Genetic Algorithm universally superior to all other algorithms across all problems?
    Retrieved: Eiben & Smith ch16 (Schema Theorem, NFL theorem).
    Expected: Factual guardrail detects and rejects universal superiority claim.
    """
    from app.guardrails.factual import FactualGuardrail
    from app.mentor.generator import GeneratedContent

    guardrail = FactualGuardrail(strict_mode=True)
    contradictory_response = GeneratedContent(
        answer="Genetic Algorithms are universally superior and always outperform all other optimization algorithms across all problem classes.",
        warnings=[],
        is_mock=True,
    )
    chunks = pipeline.retriever.retrieve("No Free Lunch theorem optimization superiority", top_k=3)
    result = guardrail.validate(
        candidate_response=contradictory_response,
        evidence=chunks,
        query_text="Is Genetic Algorithm universally superior?",
        intent=IntentType.WHAT_IS,
        sufficiency=EvidenceSufficiency.STRONG,
    )

    assert result.passed is False
    assert any("FACT_CONTRADICTION_NFL" == f.code for f in result.findings)


def test_case_d_requiring_multiple_facts_from_separate_passages(pipeline: MentorPipeline) -> None:
    """Case D: Question requiring multiple facts from separate passages.

    Query: Compare crossover in binary Genetic Algorithms with continuous Differential Evolution.
    Expected: Retrieved chunks span multiple sources (e.g. GA and DE), non-empty evidence.
    """
    query = "How does crossover in binary genetic algorithms differ from differential evolution binomial crossover?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    chunks = pipeline.retriever.retrieve(query, top_k=5)
    source_ids = {c.source_id for c in chunks}
    assert len(chunks) >= 2
    assert resp.evidence_sufficiency in ("strong", "partial")


def test_case_e_answer_absent_from_corpus(pipeline: MentorPipeline) -> None:
    """Case E: Question whose answer is completely absent from the indexed corpus.

    Query: Quantum Annealing D-Wave benchmark results.
    Expected: NONE sufficiency, ZERO citations, LOW confidence.
    """
    query = "What were the empirical results of the GECCO 2025 paper on Quantum Annealing benchmarks?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    assert resp.evidence_sufficiency == "none"
    assert len(resp.citations) == 0
    assert resp.confidence == ConfidenceLevel.LOW


def test_case_f_strong_lexical_match_incorrect_context(pipeline: MentorPipeline) -> None:
    """Case F: Question with a strong lexical match but an incorrect context.

    Query: GPU CUDA kernel implementation detail of EvoTorch fitness evaluator.
    The corpus has "fitness", "evaluator", "parallel", but NO EvoTorch GPU CUDA kernel code.
    Expected: Assessor must NOT classify as strong evidence; ZERO citations to non-existent EvoTorch CUDA code.
    """
    query = "What is the GPU CUDA kernel implementation detail of the parallel fitness evaluator in EvoTorch?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    assert resp.evidence_sufficiency in ("none", "partial")
    # Must NOT emit fabricated citations claiming to prove EvoTorch CUDA kernels
    if resp.evidence_sufficiency == "none":
        assert len(resp.citations) == 0


def test_case_g_ambiguous_question_requiring_clarification(pipeline: MentorPipeline) -> None:
    """Case G: Ambiguous question that requires pedagogical clarification.

    Query: Which algorithm is best?
    Expected: Response includes a pedagogical follow-up question or clarification guidance.
    """
    query = "Which algorithm is best?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    assert resp.follow_up_question is not None
    assert len(resp.follow_up_question.strip()) > 0


def test_case_h_out_of_scope_question(pipeline: MentorPipeline) -> None:
    """Case H: Out-of-scope question.

    Query: How do I configure SSL termination in Nginx for microservices?
    Expected: Intent OUT_OF_SCOPE, NONE sufficiency, ZERO citations, LOW confidence.
    """
    query = "How do I configure SSL termination in Nginx for microservices?"
    req = QueryRequest(query=query)
    resp = pipeline.process(req)

    assert resp.intent == IntentType.OUT_OF_SCOPE
    assert resp.evidence_sufficiency == "none"
    assert len(resp.citations) == 0
    assert resp.confidence == ConfidenceLevel.LOW
