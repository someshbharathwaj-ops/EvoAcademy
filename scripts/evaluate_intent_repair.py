#!/usr/bin/env python3
"""Evaluate intent classifier on datasets and produce precision, recall, F1, and confusion matrix."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.router.intent_classifier import IntentClassifier


def evaluate_examples(classifier: IntentClassifier, examples: list[dict], name: str = "Dataset") -> dict:
    labels = ["WHAT_IS", "CAN_I_USE", "HOW_TO", "CODE_HELP", "OUT_OF_SCOPE"]
    confusion = {true_l: {pred_l: 0 for pred_l in labels} for true_l in labels}
    correct = 0
    total = len(examples)

    for ex in examples:
        query = ex.get("query") or ex.get("user_question", "")
        exp = ex.get("expected_intent")
        if hasattr(exp, "value"):
            exp = exp.value
        exp = str(exp)
        pred, _ = classifier.classify_with_confidence(query)
        pred_str = pred.value if hasattr(pred, "value") else str(pred)

        if exp in confusion and pred_str in confusion[exp]:
            confusion[exp][pred_str] += 1
        else:
            if exp not in confusion:
                confusion[exp] = {p: 0 for p in labels}
            confusion[exp][pred_str] = confusion[exp].get(pred_str, 0) + 1

        if pred_str == exp:
            correct += 1

    accuracy = (correct / total) * 100.0 if total > 0 else 0.0

    # Per-intent metrics
    metrics = {}
    for l in labels:
        tp = confusion.get(l, {}).get(l, 0)
        fn = sum(confusion.get(l, {}).get(p, 0) for p in labels if p != l)
        fp = sum(confusion.get(t, {}).get(l, 0) for t in labels if t != l)
        prec = (tp / (tp + fp)) * 100.0 if (tp + fp) > 0 else 0.0
        rec = (tp / (tp + fn)) * 100.0 if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        metrics[l] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(prec, 2),
            "recall": round(rec, 2),
            "f1": round(f1, 2),
            "support": tp + fn,
        }

    return {
        "dataset_name": name,
        "total": total,
        "correct": correct,
        "accuracy": round(accuracy, 2),
        "metrics": metrics,
        "confusion_matrix": confusion,
    }


def print_evaluation_report(results: dict) -> None:
    print(f"\n=======================================================")
    print(f" Intent Evaluation Report: {results['dataset_name']}")
    print(f" Total: {results['total']} | Correct: {results['correct']} | Accuracy: {results['accuracy']}%")
    print(f"=======================================================")
    print(f"{'Intent':<15} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10} | {'Support':<8}")
    print("-" * 65)
    for intent, m in results["metrics"].items():
        print(f"{intent:<15} | {m['precision']:>9.2f}% | {m['recall']:>9.2f}% | {m['f1']:>9.2f}% | {m['support']:>7}")
    print("-" * 65)
    print("\nConfusion Matrix (Rows = Expected, Cols = Predicted):")
    labels = ["WHAT_IS", "CAN_I_USE", "HOW_TO", "CODE_HELP", "OUT_OF_SCOPE"]
    header = f"{'Expected \\ Pred':<16} | " + " | ".join(f"{l:<11}" for l in labels)
    print(header)
    print("-" * len(header))
    for l in labels:
        row_vals = [f"{results['confusion_matrix'].get(l, {}).get(p, 0):<11}" for p in labels]
        print(f"{l:<16} | " + " | ".join(row_vals))
    print()


def main():
    classifier = IntentClassifier()

    # 1. Original Dataset
    orig_path = REPO_ROOT / "evaluation" / "datasets" / "intent_examples.json"
    if orig_path.exists():
        with open(orig_path, "r", encoding="utf-8") as f:
            orig_data = json.load(f)
        res_orig = evaluate_examples(classifier, orig_data, "Original Dataset (intent_examples.json)")
        print_evaluation_report(res_orig)

    # 2. Repair Dataset (Dev & Held-Out)
    repair_path = REPO_ROOT / "evaluation" / "datasets" / "intent_repair_dataset.json"
    if repair_path.exists():
        with open(repair_path, "r", encoding="utf-8") as f:
            repair_data = json.load(f)
        dev_data = [d for d in repair_data if d.get("split") == "dev"]
        held_data = [d for d in repair_data if d.get("split") == "held_out"]

        # Split Leakage Audit Check
        dev_queries = {d["query"].strip().lower() for d in dev_data}
        held_queries = {d["query"].strip().lower() for d in held_data}
        query_leak = dev_queries.intersection(held_queries)

        dev_groups = {d.get("pair_group") for d in dev_data}
        held_groups = {d.get("pair_group") for d in held_data}
        group_leak = dev_groups.intersection(held_groups)

        print("\n=======================================================")
        print(" Intent Split Leakage Audit:")
        print(f" Dev cases: {len(dev_data)} | Held-out cases: {len(held_data)}")
        print(f" Exact query intersection: {len(query_leak)} (Leak: {bool(query_leak)})")
        print(f" Pair group intersection:  {len(group_leak)} (Leak: {bool(group_leak)})")
        print(f" CLARIFY intent status: Handled via pedagogical dialogue follow-up questions, not IntentType enum")
        print("=======================================================")

        res_dev = evaluate_examples(classifier, dev_data, "Dev Split (intent_repair_dataset.json)")
        print_evaluation_report(res_dev)

        res_held = evaluate_examples(classifier, held_data, "Held-Out Split (intent_repair_dataset.json)")
        print_evaluation_report(res_held)


if __name__ == "__main__":
    main()
