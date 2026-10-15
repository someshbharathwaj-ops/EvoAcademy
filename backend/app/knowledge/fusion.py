"""Reciprocal Rank Fusion (RRF) implementation for hybrid retrieval.

Combines rankings from multiple heterogeneous retrieval systems (e.g. dense vector
search and sparse BM25) into a unified, deduplicated ranking without assuming
comparable score scales.
"""

from typing import Optional
from app.models.knowledge import KnowledgeChunk


def reciprocal_rank_fusion(
    ranked_lists: Optional[list[list[KnowledgeChunk]]] = None,
    weights: Optional[list[float]] = None,
    list_names: Optional[list[str]] = None,
    rrf_k: int = 60,
    top_k: Optional[int] = 5,
    *,
    dense_results: Optional[list[KnowledgeChunk]] = None,
    bm25_results: Optional[list[KnowledgeChunk]] = None,
    dense_weight: float = 1.0,
    bm25_weight: float = 1.0,
    k: Optional[int] = None,
) -> list[KnowledgeChunk]:
    """Combines multiple ranked lists using Reciprocal Rank Fusion (RRF).

    Formula:
        RRF(d) = sum_{r in R} ( w_r / (k + rank_r(d)) )

    Where:
        - rank_r(d) is the 1-based position of chunk d in list r.
        - w_r is the configurable weight for list r (default: 1.0).
        - k is the RRF smoothing constant (default: 60).

    Args:
        ranked_lists: Sequence of ranked KnowledgeChunk lists from individual retrievers.
        weights: Optional multiplier weights for each list.
        list_names: Optional identifiers for the lists (e.g. ['dense', 'bm25']).
        rrf_k: Constant denominator offset (standard: 60).
        top_k: Maximum final fused chunks to return (None returns all).
        dense_results: Optional convenience keyword arg for dense results list.
        bm25_results: Optional convenience keyword arg for BM25 results list.
        dense_weight: Weight for dense results if using convenience kwargs.
        bm25_weight: Weight for BM25 results if using convenience kwargs.
        k: Optional alias for rrf_k.

    Returns:
        Deduplicated, re-ranked list of KnowledgeChunk instances sorted by RRF score.
    """
    if k is not None:
        rrf_k = k

    if ranked_lists is None:
        if dense_results is not None or bm25_results is not None:
            ranked_lists = [dense_results or [], bm25_results or []]
            weights = weights or [dense_weight, bm25_weight]
            list_names = list_names or ["dense", "bm25"]
        else:
            return []

    if not ranked_lists or (top_k is not None and top_k <= 0):
        return []

    # Filter out empty input lists
    active_lists = []
    active_weights = []
    active_names = []

    default_weights = weights or [1.0] * len(ranked_lists)
    default_names = list_names or [f"list_{i}" for i in range(len(ranked_lists))]

    for idx, rlist in enumerate(ranked_lists):
        if rlist:
            active_lists.append(rlist)
            active_weights.append(default_weights[idx] if idx < len(default_weights) else 1.0)
            active_names.append(default_names[idx] if idx < len(default_names) else f"list_{idx}")

    if not active_lists:
        return []

    # Map: chunk_id -> {
    #   'chunk': KnowledgeChunk,
    #   'rrf_score': float,
    #   'min_rank': int,
    #   'appearances': dict[name, (rank, score)]
    # }
    candidates: dict[str, dict] = {}

    for list_idx, (rlist, weight, name) in enumerate(
        zip(active_lists, active_weights, active_names)
    ):
        for rank_1b, chunk in enumerate(rlist, start=1):
            cid = chunk.chunk_id
            rrf_component = weight / (rrf_k + rank_1b)

            if cid not in candidates:
                candidates[cid] = {
                    "chunk": chunk.model_copy(deep=True),
                    "rrf_score": 0.0,
                    "min_rank": rank_1b,
                    "sources": {},
                }

            candidates[cid]["rrf_score"] += rrf_component
            candidates[cid]["min_rank"] = min(candidates[cid]["min_rank"], rank_1b)

            # Record rank and score from this constituent retriever
            orig_score = chunk.metadata.get(
                f"{name}_score",
                chunk.metadata.get("similarity_score", chunk.metadata.get("score")),
            )
            candidates[cid]["sources"][name] = {
                "rank": rank_1b,
                "score": orig_score,
            }

    # Stable deterministic sorting:
    # 1. Primary: descending by rrf_score
    # 2. Secondary: ascending by best single rank observed
    # 3. Tertiary: ascending by chunk_id (lexicographic tie-breaker)
    sorted_items = sorted(
        candidates.values(),
        key=lambda item: (-item["rrf_score"], item["min_rank"], item["chunk"].chunk_id),
    )

    fused_chunks: list[KnowledgeChunk] = []
    for item in sorted_items[:top_k]:
        chunk = item["chunk"]
        chunk.metadata["rrf_score"] = round(item["rrf_score"], 6)
        chunk.metadata["retrieval_mode"] = "hybrid"
        chunk.metadata["fused_sources"] = list(item["sources"].keys())

        # Attach per-source rank and score metadata for all active lists
        for name in active_names:
            if name in item["sources"]:
                chunk.metadata[f"{name}_rank"] = item["sources"][name]["rank"]
                if item["sources"][name]["score"] is not None:
                    chunk.metadata[f"{name}_score"] = item["sources"][name]["score"]
            else:
                chunk.metadata[f"{name}_rank"] = None
                chunk.metadata[f"{name}_score"] = None

        fused_chunks.append(chunk)

    return fused_chunks
