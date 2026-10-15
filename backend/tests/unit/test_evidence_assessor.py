"""Unit tests for EvidenceAssessor component.

Validates deterministic evidence sufficiency assessment (strong, partial, none),
threshold filtering, and operational error handling.
"""

import pytest

from app.knowledge.evidence_assessor import EvidenceAssessor, EvidenceSufficiency
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType


@pytest.fixture
def assessor() -> EvidenceAssessor:
    """Fixture providing an EvidenceAssessor with default thresholds."""
    return EvidenceAssessor(strong_threshold=0.65, partial_threshold=0.20)


def test_assess_strong_evidence(assessor: EvidenceAssessor) -> None:
    """Test that chunks with score >= strong_threshold yield STRONG sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="chk-001",
            source_id="src-001",
            content="Genetic algorithms use selection pressure to guide search.",
            metadata={"score": 0.82},
        ),
        KnowledgeChunk(
            chunk_id="chk-002",
            source_id="src-001",
            content="Tournament selection provides controllable selection pressure.",
            metadata={"score": 0.70},
        ),
    ]
    assessment = assessor.assess(
        query="What is selection pressure?",
        intent=IntentType.WHAT_IS,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.STRONG
    assert len(assessment.chunks) == 2
    assert assessment.max_score == 0.82
    assert "Strong evidence retrieved" in assessment.reason


def test_assess_partial_evidence(assessor: EvidenceAssessor) -> None:
    """Test that chunks with score between partial and strong yield PARTIAL sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="chk-003",
            source_id="src-002",
            content="Some optimization techniques use stochastic search methods to explore complex landscapes.",
            metadata={"score": 0.45},
        )
    ]
    assessment = assessor.assess(
        query="What is selection pressure?",
        intent=IntentType.WHAT_IS,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.PARTIAL
    assert len(assessment.chunks) == 1
    assert assessment.max_score == 0.45
    assert "Partial evidence retrieved" in assessment.reason


def test_assess_none_evidence_when_empty(assessor: EvidenceAssessor) -> None:
    """Test that empty chunks list produces NONE sufficiency."""
    assessment = assessor.assess(
        query="How to cook pasta?",
        intent=IntentType.WHAT_IS,
        chunks=[],
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []
    assert assessment.max_score == 0.0
    assert "No relevant knowledge chunks found" in assessment.reason


def test_assess_none_evidence_below_threshold(assessor: EvidenceAssessor) -> None:
    """Test that chunks with scores below partial threshold produce NONE sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="chk-004",
            source_id="src-003",
            content="Unrelated text about databases and query optimization in SQL systems across instances.",
            metadata={"score": 0.10},
        )
    ]
    assessment = assessor.assess(
        query="What is CMA-ES?",
        intent=IntentType.WHAT_IS,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []
    assert "below minimum relevance" in assessment.reason


def test_assess_operational_error_handling(assessor: EvidenceAssessor) -> None:
    """Test that operational errors explicitly yield NONE with error reasoning."""
    assessment = assessor.assess(
        query="What is crossover?",
        intent=IntentType.WHAT_IS,
        chunks=[],
        operational_error="ChromaDB connection refused",
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []
    assert "operational error" in assessment.reason.lower()
    assert "ChromaDB connection refused" in assessment.reason


def test_assess_out_of_scope_bypass(assessor: EvidenceAssessor) -> None:
    """Test that OUT_OF_SCOPE intent immediately yields NONE sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="chk-005",
            source_id="src-001",
            content="Genetic algorithms content with sufficient length to pass the validation check in assessor.",
            metadata={"score": 0.90},
        )
    ]
    assessment = assessor.assess(
        query="What is chocolate cake?",
        intent=IntentType.OUT_OF_SCOPE,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []
    assert "outside the scope" in assessment.reason.lower()


# =========================================================================
# Phase 8: Specific Evidence-Scoring Regression Tests
# =========================================================================

def test_assess_exact_technical_lexical_match_yields_strong(assessor: EvidenceAssessor) -> None:
    """Verifies that high term coverage on exact technical queries with strong BM25 signal yields STRONG."""
    chunks = [
        KnowledgeChunk(
            chunk_id="nsga2-01",
            source_id="moo_deb",
            source_title="NSGA-II Fast Non-dominated Sorting Algorithm",
            section_path=["Multi-Objective", "Sorting"],
            content="NSGA-II performs fast non-dominated sorting and crowding distance computation to rank solutions.",
            metadata={"bm25_score": 8.5, "dense_score": None},
        )
    ]
    assessment = assessor.assess(
        query="How does NSGA-II non-dominated sorting rank solutions?",
        intent=IntentType.HOW_TO,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.STRONG
    assert len(assessment.chunks) == 1
    assert assessment.max_score >= 0.65


def test_assess_weak_lexical_match_prevented_from_strong(assessor: EvidenceAssessor) -> None:
    """Verifies that a weak lexical match (matching only 1 coincidental word out of several) is rejected as NONE."""
    chunks = [
        KnowledgeChunk(
            chunk_id="db-01",
            source_id="sql_db",
            source_title="Relational Database Systems",
            section_path=["Databases"],
            content="Database indexes improve lookup performance for transaction algorithms and query optimization.",
            metadata={"bm25_score": 4.5, "dense_score": None},
        )
    ]
    assessment = assessor.assess(
        query="What is selection pressure in genetic algorithms?",
        intent=IntentType.WHAT_IS,
        chunks=chunks,
    )
    # Only the word 'algorithms' matched, coverage < 0.35 -> must be NONE, not STRONG!
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []
    assert assessment.max_score < 0.20


def test_assess_irrelevant_passage_yields_none(assessor: EvidenceAssessor) -> None:
    """Verifies that a completely irrelevant passage yields NONE sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="irr-01",
            source_id="culinary_guide",
            source_title="Italian Cooking Techniques",
            section_path=["Culinary"],
            content="Boil salted water and cook pasta until al dente before tossing with fresh olive oil and basil.",
            metadata={"dense_score": 0.05, "bm25_score": 0.1},
        )
    ]
    assessment = assessor.assess(
        query="How does CMA-ES adapt covariance matrices?",
        intent=IntentType.HOW_TO,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.NONE
    assert assessment.chunks == []


def test_assess_partial_term_coverage_yields_partial(assessor: EvidenceAssessor) -> None:
    """Verifies that moderate lexical term coverage yields PARTIAL sufficiency."""
    chunks = [
        KnowledgeChunk(
            chunk_id="partial-01",
            source_id="opt_intro",
            source_title="Introduction to Optimization",
            section_path=["General"],
            content="Continuous optimization problems adjust step size and direction in search landscapes.",
            metadata={"bm25_score": 3.0, "dense_score": None},
        )
    ]
    assessment = assessor.assess(
        query="Rechenberg step size adaptation",
        intent=IntentType.HOW_TO,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.PARTIAL
    assert len(assessment.chunks) == 1
    assert 0.20 <= assessment.max_score < 0.65


def test_assess_hybrid_dense_and_bm25_agreement(assessor: EvidenceAssessor) -> None:
    """Verifies that mutual agreement between dense vector proximity and lexical keywords produces high-confidence STRONG."""
    chunks = [
        KnowledgeChunk(
            chunk_id="hybrid-01",
            source_id="cma_es_guide",
            source_title="Covariance Matrix Adaptation",
            section_path=["Continuous Optimization"],
            content="CMA-ES updates covariance matrices for continuous search spaces with step size sigma control.",
            metadata={"dense_score": 0.72, "bm25_score": 7.2},
        )
    ]
    assessment = assessor.assess(
        query="How does CMA-ES adapt covariance matrices?",
        intent=IntentType.HOW_TO,
        chunks=chunks,
    )
    assert assessment.sufficiency == EvidenceSufficiency.STRONG
    assert assessment.max_score >= 0.72

