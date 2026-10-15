#!/usr/bin/env python3
"""Retrieval Evaluation Script (Phase 7).

Evaluates and compares Dense Vector Search, BM25 Sparse Search, and
Hybrid Retrieval (Dense + BM25 + Reciprocal Rank Fusion) across a diagnostic
benchmark of Evolutionary Computation queries.

Metrics reported:
- Recall@1, Recall@3, Recall@5
- Precision@3, Precision@5
- Mean Reciprocal Rank (MRR)
- Average Latency (ms)
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

# Add backend directory to path
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root / "backend"))

from app.core.config import settings
from app.knowledge.retriever import KnowledgeRetriever


def evaluate_mode(
    retriever: KnowledgeRetriever,
    benchmark_data: list[dict],
    mode: str,
    top_k: int = 5,
) -> dict:
    """Evaluates a single retrieval mode over benchmark queries."""
    retriever.retrieval_mode = mode

    total_queries = len(benchmark_data)
    hits_at_1 = 0
    hits_at_3 = 0
    hits_at_5 = 0
    precision_3_list = []
    precision_5_list = []
    reciprocal_ranks = []
    latencies = []

    per_query_results = []

    for item in benchmark_data:
        qid = item["query_id"]
        query_text = item["query"]
        target_ids = set(item.get("target_chunk_ids", []))
        target_src = item.get("target_source_id")

        start_time = time.perf_counter()
        retrieved_chunks = retriever.retrieve(query_text, top_k=top_k)
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        latencies.append(elapsed_ms)

        retrieved_ids = [c.chunk_id for c in retrieved_chunks]

        # Check relevance: matches target chunk_id OR matches target source_id
        is_relevant = []
        for c in retrieved_chunks:
            match = (c.chunk_id in target_ids) or (target_src and c.source_id == target_src)
            is_relevant.append(match)

        # Hits@k (Recall@k)
        hit_1 = 1 if (len(is_relevant) >= 1 and is_relevant[0]) else 0
        hit_3 = 1 if any(is_relevant[:3]) else 0
        hit_5 = 1 if any(is_relevant[:5]) else 0

        hits_at_1 += hit_1
        hits_at_3 += hit_3
        hits_at_5 += hit_5

        # Precision@k
        rel_3 = sum(is_relevant[:3])
        p_3 = rel_3 / 3.0 if len(is_relevant) >= 3 else (rel_3 / len(is_relevant) if is_relevant else 0.0)
        precision_3_list.append(p_3)

        rel_5 = sum(is_relevant[:5])
        p_5 = rel_5 / 5.0 if len(is_relevant) >= 5 else (rel_5 / len(is_relevant) if is_relevant else 0.0)
        precision_5_list.append(p_5)

        # Reciprocal Rank (first relevant item)
        rr = 0.0
        first_rel_rank = None
        for rank_idx, rel in enumerate(is_relevant, start=1):
            if rel:
                rr = 1.0 / rank_idx
                first_rel_rank = rank_idx
                break
        reciprocal_ranks.append(rr)

        per_query_results.append({
            "query_id": qid,
            "query": query_text,
            "category": item.get("category", ""),
            "retrieved_chunk_ids": retrieved_ids,
            "first_relevant_rank": first_rel_rank,
            "reciprocal_rank": round(rr, 4),
            "hit_at_1": hit_1,
            "hit_at_3": hit_3,
            "hit_at_5": hit_5,
            "latency_ms": round(elapsed_ms, 2),
        })

    mrr = sum(reciprocal_ranks) / total_queries if total_queries > 0 else 0.0
    r_at_1 = hits_at_1 / total_queries if total_queries > 0 else 0.0
    r_at_3 = hits_at_3 / total_queries if total_queries > 0 else 0.0
    r_at_5 = hits_at_5 / total_queries if total_queries > 0 else 0.0
    p_at_3 = sum(precision_3_list) / total_queries if total_queries > 0 else 0.0
    p_at_5 = sum(precision_5_list) / total_queries if total_queries > 0 else 0.0
    avg_latency = sum(latencies) / total_queries if total_queries > 0 else 0.0

    return {
        "mode": mode,
        "total_queries": total_queries,
        "metrics": {
            "mrr": round(mrr, 4),
            "recall_at_1": round(r_at_1, 4),
            "recall_at_3": round(r_at_3, 4),
            "recall_at_5": round(r_at_5, 4),
            "precision_at_3": round(p_at_3, 4),
            "precision_at_5": round(p_at_5, 4),
            "avg_latency_ms": round(avg_latency, 2),
        },
        "query_results": per_query_results,
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate EvoAcademy Retrieval Pipeline.")
    parser.add_argument(
        "--dataset",
        type=str,
        default=str(repo_root / "evaluation" / "datasets" / "retrieval_benchmark.json"),
        help="Path to retrieval benchmark JSON file.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(repo_root / "evaluation" / "reports" / "retrieval_comparison_report.json"),
        help="Path to save evaluation report.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of chunks to retrieve per query.",
    )
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        print(f"Error: Dataset file not found at {dataset_path}")
        sys.exit(1)

    with open(dataset_path, "r", encoding="utf-8") as f:
        benchmark_data = json.load(f)

    print("=" * 80)
    print("EvoAcademy Phase 7 — Minimal Retrieval Evaluation")
    print(f"Benchmark: {dataset_path.name} ({len(benchmark_data)} queries)")
    print("Comparing Modes: Dense Vector Search vs. BM25 Sparse vs. Hybrid (RRF)")
    print("=" * 80)

    retriever = KnowledgeRetriever(top_k=args.top_k, min_score=0.0)

    modes = ["dense", "bm25", "hybrid"]
    results = {}

    for mode in modes:
        print(f"\nEvaluating mode: [{mode.upper()}] ...")
        eval_res = evaluate_mode(retriever, benchmark_data, mode=mode, top_k=args.top_k)
        results[mode] = eval_res
        m = eval_res["metrics"]
        print(
            f"  MRR: {m['mrr']:.4f} | Recall@1: {m['recall_at_1']:.4f} | "
            f"Recall@3: {m['recall_at_3']:.4f} | Recall@5: {m['recall_at_5']:.4f} | "
            f"Avg Latency: {m['avg_latency_ms']:.2f} ms"
        )

    # Comparative Summary Table
    print("\n" + "=" * 80)
    print("RETRIEVAL PERFORMANCE COMPARISON SUMMARY")
    print("=" * 80)
    header = f"{'Metric':<18} | {'Dense Vector':<14} | {'BM25 Sparse':<14} | {'Hybrid (RRF)':<14} | {'Winner / Delta':<14}"
    print(header)
    print("-" * 80)

    metrics_keys = [
        ("MRR", "mrr"),
        ("Recall@1", "recall_at_1"),
        ("Recall@3", "recall_at_3"),
        ("Recall@5", "recall_at_5"),
        ("Precision@3", "precision_at_3"),
        ("Precision@5", "precision_at_5"),
        ("Latency (ms)", "avg_latency_ms"),
    ]

    for label, key in metrics_keys:
        d_val = results["dense"]["metrics"][key]
        b_val = results["bm25"]["metrics"][key]
        h_val = results["hybrid"]["metrics"][key]

        if "latency" in key:
            note = f"BM25 fastest"
            row = f"{label:<18} | {d_val:<14.2f} | {b_val:<14.2f} | {h_val:<14.2f} | {note:<14}"
        else:
            diff = h_val - max(d_val, b_val)
            delta_str = f"+{diff:.4f}" if diff > 0 else f"{diff:.4f}"
            row = f"{label:<18} | {d_val:<14.4f} | {b_val:<14.4f} | {h_val:<14.4f} | {delta_str:<14}"
        print(row)
    print("=" * 80)

    # Save detailed JSON output
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "benchmark_file": str(dataset_path),
                "num_queries": len(benchmark_data),
                "top_k": args.top_k,
                "summary": {m: results[m]["metrics"] for m in modes},
                "detailed_results": results,
            },
            f,
            indent=2,
        )
    print(f"\nDetailed evaluation results saved to: {out_path}")


if __name__ == "__main__":
    main()
