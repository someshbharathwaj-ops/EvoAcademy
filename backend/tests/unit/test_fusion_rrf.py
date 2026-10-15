"""Unit tests for Reciprocal Rank Fusion (RRF) algorithm (Phase 7)."""

import pytest

from app.knowledge.fusion import reciprocal_rank_fusion
from app.models.knowledge import KnowledgeChunk


@pytest.fixture
def chunk_a() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk_a",
        source_id="doc_1",
        content="Differential Evolution uses vector differences for mutation.",
        metadata={"similarity_score": 0.95},
    )


@pytest.fixture
def chunk_b() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk_b",
        source_id="doc_2",
        content="NSGA-II uses non-dominated sorting and crowding distance.",
        metadata={"similarity_score": 0.85},
    )


@pytest.fixture
def chunk_c() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk_c",
        source_id="doc_3",
        content="CMA-ES updates covariance matrices for continuous search.",
        metadata={"similarity_score": 0.75},
    )


@pytest.fixture
def chunk_d() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk_d",
        source_id="doc_4",
        content="Particle Swarm Optimization simulates flocking behavior.",
        metadata={"similarity_score": 0.65},
    )


def test_rrf_mathematical_calculation(
    chunk_a: KnowledgeChunk,
    chunk_b: KnowledgeChunk,
    chunk_c: KnowledgeChunk,
) -> None:
    """Verify exact formula: RRF(d) = sum(w_r / (k + rank_r(d))) with 1-based ranks."""
    dense_list = [chunk_a, chunk_b]  # rank 1, 2
    bm25_list = [chunk_b, chunk_c]   # rank 1, 2

    k = 60
    w_dense = 1.0
    w_bm25 = 1.0

    # Expected:
    # chunk_a: dense_rank=1, bm25_rank=None -> 1.0 / (60 + 1) = 1/61 =~ 0.01639344
    # chunk_b: dense_rank=2, bm25_rank=1    -> 1.0 / (60 + 2) + 1.0 / (60 + 1) = 1/62 + 1/61 =~ 0.03252251
    # chunk_c: dense_rank=None, bm25_rank=2 -> 1.0 / (60 + 2) = 1/62 =~ 0.01612903
    expected_score_b = (1.0 / 62.0) + (1.0 / 61.0)
    expected_score_a = 1.0 / 61.0
    expected_score_c = 1.0 / 62.0

    fused = reciprocal_rank_fusion(
        dense_results=dense_list,
        bm25_results=bm25_list,
        k=k,
        dense_weight=w_dense,
        bm25_weight=w_bm25,
    )

    assert len(fused) == 3
    # chunk_b should be first because it appears in both lists
    assert fused[0].chunk_id == "chunk_b"
    assert pytest.approx(fused[0].metadata["rrf_score"], abs=1e-4) == expected_score_b
    assert fused[0].metadata["dense_rank"] == 2
    assert fused[0].metadata["bm25_rank"] == 1

    assert fused[1].chunk_id == "chunk_a"
    assert pytest.approx(fused[1].metadata["rrf_score"], abs=1e-4) == expected_score_a
    assert fused[1].metadata["dense_rank"] == 1
    assert fused[1].metadata["bm25_rank"] is None

    assert fused[2].chunk_id == "chunk_c"
    assert pytest.approx(fused[2].metadata["rrf_score"], abs=1e-4) == expected_score_c
    assert fused[2].metadata["dense_rank"] is None
    assert fused[2].metadata["bm25_rank"] == 2


def test_rrf_configurable_weights_and_k(
    chunk_a: KnowledgeChunk,
    chunk_b: KnowledgeChunk,
) -> None:
    """Verify behavior with asymmetric weights and custom rank constant k."""
    fused = reciprocal_rank_fusion(
        dense_results=[chunk_a],
        bm25_results=[chunk_b],
        k=10,
        dense_weight=2.0,
        bm25_weight=1.0,
    )
    assert fused[0].chunk_id == "chunk_a"
    assert pytest.approx(fused[0].metadata["rrf_score"], abs=1e-4) == 2.0 / 11.0
    assert fused[1].chunk_id == "chunk_b"
    assert pytest.approx(fused[1].metadata["rrf_score"], abs=1e-4) == 1.0 / 11.0


def test_rrf_empty_lists(chunk_a: KnowledgeChunk) -> None:
    """Verify graceful handling when one or both lists are empty."""
    # Both empty
    assert reciprocal_rank_fusion(ranked_lists=[[], []]) == []
    assert reciprocal_rank_fusion(dense_results=[], bm25_results=[]) == []

    # Dense empty, BM25 populated
    fused_bm25_only = reciprocal_rank_fusion(dense_results=[], bm25_results=[chunk_a])
    assert len(fused_bm25_only) == 1
    assert fused_bm25_only[0].chunk_id == "chunk_a"
    assert fused_bm25_only[0].metadata.get("dense_rank") is None
    assert fused_bm25_only[0].metadata["bm25_rank"] == 1

    # Dense populated, BM25 empty
    fused_dense_only = reciprocal_rank_fusion(dense_results=[chunk_a], bm25_results=[])
    assert len(fused_dense_only) == 1
    assert fused_dense_only[0].chunk_id == "chunk_a"
    assert fused_dense_only[0].metadata["dense_rank"] == 1
    assert fused_dense_only[0].metadata.get("bm25_rank") is None


def test_rrf_deduplication_and_limit(
    chunk_a: KnowledgeChunk,
    chunk_b: KnowledgeChunk,
    chunk_c: KnowledgeChunk,
    chunk_d: KnowledgeChunk,
) -> None:
    """Verify duplicate chunks are merged and top_k limit is enforced post-fusion."""
    dense_list = [chunk_a, chunk_b, chunk_c, chunk_d]
    bm25_list = [chunk_c, chunk_b, chunk_a]

    # Without limit: 4 distinct chunks
    fused_all = reciprocal_rank_fusion(ranked_lists=[dense_list, bm25_list], top_k=None)
    assert len(fused_all) == 4

    # With limit top_k=2: exactly top 2 items returned
    fused_top2 = reciprocal_rank_fusion(ranked_lists=[dense_list, bm25_list], top_k=2)
    assert len(fused_top2) == 2
    # Both chunk_a, chunk_b, chunk_c appeared in both lists, chunk_d only in dense
    ids = [c.chunk_id for c in fused_top2]
    assert "chunk_d" not in ids


def test_rrf_stable_tie_breaking() -> None:
    """Verify identical RRF scores are deterministically ordered by min_rank and chunk_id."""
    # Create two chunks that will get the exact same RRF score
    c1 = KnowledgeChunk(chunk_id="chunk_zebra", source_id="s1", content="Text 1")
    c2 = KnowledgeChunk(chunk_id="chunk_alpha", source_id="s2", content="Text 2")

    # In single list: rank 1 vs rank 2 gives different scores.
    # But if c1 is rank 1 in dense (1/61) and c2 is rank 1 in bm25 (1/61) with equal weights:
    # Both have rrf_score = 1/61, min_rank = 1.
    # Tie-break should sort alphabetically by chunk_id -> chunk_alpha before chunk_zebra
    fused = reciprocal_rank_fusion(
        dense_results=[c1],
        bm25_results=[c2],
        k=60,
        dense_weight=1.0,
        bm25_weight=1.0,
    )
    assert len(fused) == 2
    assert fused[0].chunk_id == "chunk_alpha"
    assert fused[1].chunk_id == "chunk_zebra"
