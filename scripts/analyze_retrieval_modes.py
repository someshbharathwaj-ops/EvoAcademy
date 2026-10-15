#!/usr/bin/env python3
"""Comprehensive retrieval failure diagnostic comparing dense, BM25, and hybrid retrieval."""

import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.knowledge.retriever import KnowledgeRetriever
from app.models.query import Query


def analyze_modes():
    dataset_path = REPO_ROOT / "evaluation" / "datasets" / "answer_quality_v1.json"
    with open(dataset_path, "r", encoding="utf-8") as f:
        cases = json.load(f)

    # Initialize retrievers for each mode
    dense_retriever = KnowledgeRetriever(retrieval_mode="dense", top_k=5, min_score=0.0)
    bm25_retriever = KnowledgeRetriever(retrieval_mode="bm25", top_k=5, min_score=0.0)
    hybrid_retriever = KnowledgeRetriever(retrieval_mode="hybrid", top_k=5, min_score=0.0)

    modes = {
        "dense": dense_retriever,
        "bm25": bm25_retriever,
        "hybrid": hybrid_retriever,
    }

    eval_results = {"dense": [], "bm25": [], "hybrid": []}
    case_diagnostics = []

    for c in cases:
        case_id = c.get("case_id")
        category = c.get("category")
        query_text = c.get("user_question") or c.get("query", "")
        expected_sources = c.get("expected_source_ids", [])
        expected_intent = c.get("expected_intent")

        # Skip out of scope cases for retrieval metrics
        if category in ("out_of_scope", "insufficient_evidence"):
            continue

        diag_entry = {
            "case_id": case_id,
            "category": category,
            "query": query_text,
            "expected_source_ids": expected_sources,
            "modes": {},
        }

        for m_name, ret in modes.items():
            chunks = ret.retrieve(query_text, top_k=5)
            r_sources = [ch.source_id for ch in chunks]
            r_chunks = [ch.chunk_id for ch in chunks]
            dense_scores = [ch.metadata.get("dense_score") for ch in chunks]
            bm25_scores = [ch.metadata.get("bm25_score") for ch in chunks]
            rrf_scores = [ch.metadata.get("rrf_score") for ch in chunks]

            # Recall@k
            matched = set(r_sources).intersection(set(expected_sources))
            recall = len(matched) / len(expected_sources) if expected_sources else 1.0

            # MRR
            rr = 0.0
            for rank_1b, sid in enumerate(r_sources, start=1):
                if sid in expected_sources:
                    rr = 1.0 / rank_1b
                    break

            eval_results[m_name].append({"recall": recall, "rr": rr})
            diag_entry["modes"][m_name] = {
                "retrieved_source_ids": r_sources,
                "retrieved_chunk_ids": r_chunks,
                "dense_scores": dense_scores,
                "bm25_scores": bm25_scores,
                "rrf_scores": rrf_scores,
                "recall_at_5": round(recall, 4),
                "reciprocal_rank": round(rr, 4),
            }

        # Failure diagnosis for hybrid retrieval
        hyb_recall = diag_entry["modes"]["hybrid"]["recall_at_5"]
        if hyb_recall < 1.0:
            dense_has = diag_entry["modes"]["dense"]["recall_at_5"] > 0
            bm25_has = diag_entry["modes"]["bm25"]["recall_at_5"] > 0

            if not dense_has and not bm25_has:
                # Neither candidate list found it
                if category == "ambiguous_clarification":
                    failure_cat = "7. Query is ambiguous or underspecified"
                else:
                    failure_cat = "3. Candidate generation fails (neither dense nor BM25 returned expected source in top-k)"
            elif (dense_has or bm25_has) and hyb_recall == 0:
                failure_cat = "5. Fusion degrades a good ranking"
            elif hyb_recall > 0 and hyb_recall < 1.0:
                failure_cat = "4. Dense or BM25 ranking fails (partial recall of multi-source expectation)"
            else:
                failure_cat = "2. Relevant content exists but chunking obscures it"

            diag_entry["failure_category"] = failure_cat
        else:
            diag_entry["failure_category"] = "None (Retrieval Succeeded)"

        case_diagnostics.append(diag_entry)

    # Compute summary metrics
    summary = {}
    for m_name in ("dense", "bm25", "hybrid"):
        recalls = [r["recall"] for r in eval_results[m_name]]
        rrs = [r["rr"] for r in eval_results[m_name]]
        summary[m_name] = {
            "mean_recall_at_5": round(sum(recalls) / len(recalls), 4) if recalls else 0.0,
            "mean_mrr": round(sum(rrs) / len(rrs), 4) if rrs else 0.0,
            "fully_recalled_cases": sum(1 for r in recalls if r >= 1.0),
            "total_evaluated_cases": len(recalls),
        }

    output = {
        "summary": summary,
        "cases": case_diagnostics,
    }

    out_path = REPO_ROOT / "evaluation" / "reports" / "retrieval_comparison_report.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("==================================================")
    print("      Retrieval Modes Comparison Summary          ")
    print("==================================================")
    for m_name, s in summary.items():
        print(f"Mode: {m_name.upper():<7} | Recall@5: {s['mean_recall_at_5']:.4f} | MRR: {s['mean_mrr']:.4f} | Perfect Cases: {s['fully_recalled_cases']}/{s['total_evaluated_cases']}")
    print(f"Report written to: {out_path}")


if __name__ == "__main__":
    analyze_modes()
