#!/usr/bin/env python3
"""EvoAcademy Benchmark and Model-Readiness Evaluation Runner.

Orchestrates offline benchmark suites measuring intent classification accuracy,
evidence grounding compliance, citation provenance, pedagogical alignment,
static code syntax safety via AST, quality gate checks, and baseline regression detection.

Usage:
    # Full benchmark evaluation with Phase 6 quality gates:
    python scripts/evaluate.py --quality-gate

    # Compare current run against Phase 5 baseline:
    python scripts/evaluate.py --baseline evaluation/results/baseline_phase5.json

    # Fast intent-only classification benchmark:
    python scripts/evaluate.py --intent-only

    # Explicitly save current run as a versioned baseline snapshot:
    python scripts/evaluate.py --save-baseline evaluation/results/baseline_phase6.json

    # Select response generator (mock or local):
    python scripts/evaluate.py --generator mock
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import uuid

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("EVO_EMBEDDING_PROVIDER", "mock")

from app.evaluation.benchmark import DEFAULT_QUALITY_GATES, BenchmarkRunner
from app.evaluation.evaluator import MentorEvaluator
from app.evaluation.intent_evaluator import evaluate_intent_classification
from app.mentor.generator import get_response_generator
from app.mentor.pipeline import MentorPipeline
from app.models.evaluation import EvaluationReport, IntentClassificationReport


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="EvoAcademy Benchmark and Model-Readiness Evaluation Runner."
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default="evaluation/datasets/questions.json",
        help="Path to evaluation questions dataset JSON.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="evaluation/results",
        help="Directory where evaluation result reports will be saved.",
    )
    parser.add_argument(
        "--intent",
        type=str,
        default=None,
        help="Filter evaluation cases by intent (WHAT_IS, CAN_I_USE, HOW_TO, CODE_HELP, OUT_OF_SCOPE).",
    )
    parser.add_argument(
        "--tag",
        type=str,
        default=None,
        help="Filter evaluation cases by topic tag (e.g., operators, cma_es, syntax).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of evaluation cases to process.",
    )
    parser.add_argument(
        "--generator",
        type=str,
        default="mock",
        choices=["mock", "local", "hosted"],
        help="Response generator backend to evaluate ('mock', 'local', or 'hosted').",
    )
    parser.add_argument(
        "--intent-only",
        action="store_true",
        help="Run intent classification evaluation only (<100ms, confusion matrix, precision/recall/F1).",
    )
    parser.add_argument(
        "--quality-gate",
        action="store_true",
        help="Enforce strict quality gates (exits with code 1 if any gate fails).",
    )
    parser.add_argument(
        "--baseline",
        type=str,
        default=None,
        help="Path to previous evaluation report JSON to perform regression comparison against.",
    )
    parser.add_argument(
        "--save-baseline",
        type=str,
        default=None,
        help="Explicitly save this run's report to the designated immutable baseline file path.",
    )
    parser.add_argument(
        "--profile",
        type=str,
        default="offline",
        choices=["offline", "integration"],
        help="Evaluation execution profile ('offline' uses mock embedding provider).",
    )
    return parser.parse_args()


def print_intent_report(report: IntentClassificationReport) -> None:
    """Prints formatted terminal table of intent classification performance."""
    print("-" * 78)
    print("INTENT CLASSIFICATION DETAILED METRICS:")
    print(f"  Overall Accuracy:     {report.accuracy * 100:6.1f}%")
    print(f"  Macro-Averaged F1:    {report.macro_f1:6.4f}")
    print(f"  Weighted-Averaged F1: {report.weighted_f1:6.4f}")
    print("-" * 78)
    print(f"  {'Intent':<14} | {'Precision':<10} | {'Recall':<8} | {'F1-Score':<9} | {'Support':<7}")
    print("  " + "-" * 56)
    for intent_name, m in report.per_intent.items():
        print(
            f"  {intent_name:<14} | {m.precision * 100:6.1f}%    | "
            f"{m.recall * 100:6.1f}% | {m.f1_score:7.4f}  | {m.support:<7}"
        )

    print("-" * 78)
    print("CONFUSION MATRIX (Rows: Expected, Columns: Predicted):")
    intents = list(report.confusion_matrix.keys())
    header = f"  {'Expected \\ Pred':<16} | " + " | ".join(f"{i[:7]:<7}" for i in intents)
    print(header)
    print("  " + "-" * (len(header) - 2))
    for exp in intents:
        row_str = " | ".join(f"{report.confusion_matrix[exp].get(p, 0):<7}" for p in intents)
        print(f"  {exp:<16} | {row_str}")

    if report.misclassifications:
        print("-" * 78)
        print(f"MISCLASSIFIED EXAMPLES ({len(report.misclassifications)} cases):")
        for m in report.misclassifications[:10]:
            print(f"  * [{m['case_id']}] Expected: {m['expected']} -> Predicted: {m['predicted']} (conf: {m['confidence']})")
            print(f"      Query: {m['query'][:65]}...")
        if len(report.misclassifications) > 10:
            print(f"  * ... and {len(report.misclassifications) - 10} additional misclassifications")
    else:
        print("-" * 78)
        print("MISCLASSIFIED EXAMPLES (0 cases): None. 100% correct classification.")


def print_summary(report: EvaluationReport) -> None:
    """Print clean formatted terminal summary table of benchmark results."""
    print("\n" + "=" * 78)
    print(f"  EVOACADEMY BENCHMARK EVALUATION REPORT -- {report.run_id}")
    print("=" * 78)
    print(f"Timestamp:       {report.timestamp.isoformat()}")
    print(f"Total Cases:     {report.total_cases}")
    print(f"Passed Cases:    {report.passed_cases} ({report.metrics.get('overall_pass_rate', 0.0) * 100:.1f}%)")
    print(f"Failed Cases:    {report.total_cases - report.passed_cases}")
    print(f"Avg Latency:     {report.metrics.get('avg_latency_ms', 0.0):.2f} ms")
    print("-" * 78)
    print("CORE METRIC SUMMARY:")
    for metric_name, score in report.metrics.items():
        if metric_name != "avg_latency_ms":
            bar = "#" * int(score * 20) + "-" * (20 - int(score * 20))
            print(f"  {metric_name:<34} : {score * 100:6.1f}%  [{bar}]")
    print("-" * 78)
    print("PER-INTENT BREAKDOWN:")
    print(f"  {'Intent':<16} | {'Cases':<6} | {'Intent Acc':<12} | {'Pass Rate':<10}")
    print("  " + "-" * 52)
    for intent_name, data in report.per_intent_metrics.items():
        print(
            f"  {intent_name:<16} | {int(data['total']):<6} | "
            f"{data['intent_accuracy'] * 100:6.1f}%     | {data['pass_rate'] * 100:6.1f}%"
        )
    print("-" * 78)
    print("PER-DIFFICULTY BREAKDOWN:")
    for diff, data in report.per_difficulty_metrics.items():
        print(f"  {diff.capitalize():<16} : {int(data['total'])} cases, {data['pass_rate'] * 100:.1f}% pass rate")

    if report.intent_report:
        print_intent_report(report.intent_report)

    print("-" * 78)
    print("QUALITY GATES:")
    for gate in report.quality_gates:
        status = "PASSED [OK]" if gate.passed else "FAILED [X]"
        print(f"  {gate.name:<34} : {gate.actual_value * 100:5.1f}% (target: {gate.threshold * 100:5.1f}%) -> {status}")

    if report.failures:
        print("-" * 78)
        print(f"FAILURE DIAGNOSTICS ({len(report.failures)} cases):")
        for fail in report.failures[:10]:
            print(f"  * [{fail['case_id']}] {fail['query'][:60]}...")
            for r in fail["reasons"]:
                print(f"      - {r}")
        if len(report.failures) > 10:
            print(f"  * ... and {len(report.failures) - 10} additional failures (see report JSON)")

    if report.regression_diff:
        print("-" * 78)
        print("REGRESSION COMPARISON VS BASELINE:")
        diff = report.regression_diff
        print(f"  Baseline Run ID:  {diff.baseline_run_id}")
        print(f"  Newly Failing:    {len(diff.newly_failing)} {diff.newly_failing}")
        print(f"  Newly Passing:    {len(diff.newly_passing)} {diff.newly_passing}")
        print(f"  Stable Passing:   {len(diff.stable_passing)}")
        print(f"  Stable Failing:   {len(diff.stable_failing)}")
        if diff.missing_cases:
            print(f"  Missing Cases:    {len(diff.missing_cases)} {diff.missing_cases}")
        if diff.new_cases:
            print(f"  New Cases:        {len(diff.new_cases)} {diff.new_cases}")

        if diff.metric_deltas:
            print("  Metric Deltas:")
            for m_name, d_val in diff.metric_deltas.items():
                sign = "+" if d_val >= 0 else ""
                print(f"    {m_name:<32}: {sign}{d_val * 100:.2f}%")

        if diff.has_regressions:
            print("  STATUS: ! REGRESSIONS DETECTED!")
        else:
            print("  STATUS: [OK] ZERO REGRESSIONS DETECTED.")
    print("=" * 78 + "\n")


def main() -> int:
    args = parse_args()

    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = REPO_ROOT / dataset_path

    if not dataset_path.exists():
        print(f"ERROR: Dataset not found at {dataset_path}", file=sys.stderr)
        return 1

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = REPO_ROOT / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Intent-Only Evaluation Mode
    if args.intent_only:
        print(f"Running intent-only classification evaluation on {dataset_path}...")
        runner = BenchmarkRunner()
        cases = runner.load_dataset(dataset_path)
        intent_report = evaluate_intent_classification(cases)
        print("\n" + "=" * 78)
        print("  EVOACADEMY INTENT CLASSIFICATION EVALUATION REPORT")
        print("=" * 78)
        print_intent_report(intent_report)
        print("=" * 78 + "\n")
        return 0

    # 2. End-to-End Pipeline Evaluation
    run_id = f"eval-{uuid.uuid4().hex[:8]}"

    # Instantiate configured response generator
    generator = get_response_generator(args.generator)
    pipeline = MentorPipeline(generator=generator)
    evaluator = MentorEvaluator()
    runner = BenchmarkRunner(evaluator=evaluator, pipeline=pipeline)

    print(f"Starting EvoAcademy benchmark run '{run_id}'...")
    print(f"Dataset:    {dataset_path}")
    print(f"Generator:  {args.generator} ({generator.__class__.__name__})")
    print(f"Profile:    {args.profile}")
    if args.intent:
        print(f"Filter:     Intent = {args.intent}")
    if args.tag:
        print(f"Filter:     Tag = {args.tag}")
    if args.limit:
        print(f"Limit:      {args.limit} cases")

    report = runner.run_benchmark(
        dataset_path=dataset_path,
        filter_intent=args.intent,
        filter_tag=args.tag,
        limit=args.limit,
        run_id=run_id,
        metadata={
            "profile": args.profile,
            "filter_intent": args.intent,
            "filter_tag": args.tag,
            "limit": args.limit,
            "generator": args.generator,
            "generator_class": generator.__class__.__name__,
        },
    )

    # 3. Mandatory Baseline Regression Comparison
    if args.baseline:
        baseline_path = Path(args.baseline)
        if not baseline_path.is_absolute():
            baseline_path = REPO_ROOT / baseline_path

        if not baseline_path.exists():
            print(f"ERROR: Baseline report file not found at '{baseline_path}'.", file=sys.stderr)
            return 1

        with open(baseline_path, "r", encoding="utf-8") as f:
            try:
                base_data = json.load(f)
                baseline_report = EvaluationReport(**base_data)
            except Exception as exc:
                print(f"ERROR: Incompatible or malformed baseline JSON at '{baseline_path}': {exc}", file=sys.stderr)
                return 1

        report.regression_diff = runner.compare_runs(report, baseline_report)

    # 4. Save Run Report (never overwrites a baseline automatically)
    report_file = output_dir / f"{run_id}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report.model_dump_json(indent=2))

    # 5. Explicit Baseline Snapshot Creation
    if args.save_baseline:
        save_base_path = Path(args.save_baseline)
        if not save_base_path.is_absolute():
            save_base_path = REPO_ROOT / save_base_path
        save_base_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_base_path, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))
        print(f"\n[BASELINE SAVED] Snapshot written to: {save_base_path}")

    print(f"\nReport written to: {report_file}")
    print_summary(report)

    # 6. Quality Gate Enforcement
    if args.quality_gate and not report.quality_gate_passed:
        print("ERROR: Quality gate check failed!", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
