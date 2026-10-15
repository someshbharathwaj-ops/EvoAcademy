"""Diagnostic script for Phase 9.1: Inspect Intent and Retrieval on all 67 evaluation cases."""

import json
from pathlib import Path
import sys

# Ensure backend is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path = [p for p in sys.path if not Path(p).resolve().name == "evaluation"]
backend_path = str(REPO_ROOT / "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from app.api.schemas import QueryRequest
from app.mentor.pipeline import MentorPipeline

DATASET_PATH = REPO_ROOT / "evaluation" / "datasets" / "answer_quality_v1.json"


def run_diagnostics():
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        cases = json.load(f)

    pipeline = MentorPipeline()
    retriever = pipeline.retriever

    intent_failures = []
    retrieval_failures = []
    category_intent_stats = {}

    print(f"Diagnosing {len(cases)} cases...")

    for idx, c in enumerate(cases):
        cid = c["case_id"]
        cat = c["category"]
        query = c["user_question"]
        exp_intent = c["expected_intent"]
        exp_sources = c.get("expected_source_ids", [])

        # 1. Intent check
        pred_intent, conf = pipeline.classifier.classify_with_confidence(query)
        pred_intent_str = pred_intent.value if hasattr(pred_intent, "value") else str(pred_intent)

        if cat not in category_intent_stats:
            category_intent_stats[cat] = {"total": 0, "correct": 0}
        category_intent_stats[cat]["total"] += 1

        if pred_intent_str == exp_intent:
            category_intent_stats[cat]["correct"] += 1
        else:
            intent_failures.append({
                "case_id": cid,
                "category": cat,
                "query": query,
                "expected": exp_intent,
                "predicted": pred_intent_str,
                "confidence": round(conf, 4),
            })

        # 2. Retrieval check
        if exp_sources and cat not in ("out_of_scope", "insufficient_evidence", "ambiguous_clarification"):
            # Check dense, bm25, and hybrid
            ret_chunks = retriever.retrieve(query, top_k=5)
            ret_sources = [ch.source_id for ch in ret_chunks]
            hits = set(ret_sources).intersection(set(exp_sources))

            if not hits:
                # Dense-only check
                dense_chunks, _ = retriever._retrieve_dense(query, limit=10)
                dense_sources = [ch.source_id for ch in dense_chunks]

                # BM25-only check
                bm25_chunks = retriever._retrieve_bm25(query, limit=10)
                bm25_sources = [ch.source_id for ch in bm25_chunks]

                retrieval_failures.append({
                    "case_id": cid,
                    "category": cat,
                    "query": query,
                    "expected_sources": exp_sources,
                    "hybrid_sources": ret_sources,
                    "dense_sources": dense_sources[:5],
                    "bm25_sources": bm25_sources[:5],
                    "in_dense": bool(set(dense_sources).intersection(set(exp_sources))),
                    "in_bm25": bool(set(bm25_sources).intersection(set(exp_sources))),
                })

    print(f"\nTotal Intent Failures: {len(intent_failures)} / {len(cases)} (Accuracy: {(len(cases) - len(intent_failures))/len(cases):.1%})")
    print("Intent Accuracy by Category:")
    for cat, stats in category_intent_stats.items():
        print(f"  {cat:25s}: {stats['correct']}/{stats['total']} ({stats['correct']/stats['total']:.1%})")

    print(f"\nTotal Retrieval Zero-Hits: {len(retrieval_failures)}")
    for rf in retrieval_failures:
        print(f"  [{rf['case_id']}] {rf['query'][:60]}")
        print(f"    Expected: {rf['expected_sources']}")
        print(f"    Hybrid Top-5: {rf['hybrid_sources']}")
        print(f"    In Dense-10: {rf['in_dense']}, In BM25-10: {rf['in_bm25']}")

    # Save detailed failure report
    out_path = REPO_ROOT / "evaluation" / "reports" / "retrieval_and_intent_diagnostics.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "intent_failures": intent_failures,
            "retrieval_failures": retrieval_failures,
            "category_intent_stats": category_intent_stats,
        }, f, indent=2)
    print(f"\nSaved full diagnostic log to {out_path}")


if __name__ == "__main__":
    run_diagnostics()
