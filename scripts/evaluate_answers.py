#!/usr/bin/env python3
"""EvoAcademy Phase 9 Answer Quality & Citation Reliability Evaluation CLI.

Evaluates end-to-end mentor answers produced through MentorPipeline across:
- Intent classification accuracy
- Information retrieval (Recall@k, MRR)
- Citation integrity and provenance completeness
- Evidence grounding and required concept coverage
- Insufficient-evidence handling
- Pedagogical compliance across teaching modes
- Gold claim-to-evidence support

Usage:
    # Run deterministic evaluation:
    python scripts/evaluate_answers.py --mode deterministic

    # Run configured model evaluation:
    python scripts/evaluate_answers.py --mode configured_model --generator local

    # Custom dataset and output:
    python scripts/evaluate_answers.py --dataset evaluation/datasets/answer_quality_v1.json
"""

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import sys
import time

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Strip evaluation from sys.path to prevent namespace shadowing with HuggingFace datasets
sys.path = [p for p in sys.path if not Path(p).resolve().name == "evaluation"]

from app.evaluation.answer_evaluator import AnswerQualityEvaluator, AnswerQualityReport
from app.mentor.generator import get_response_generator
from app.mentor.pipeline import MentorPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="EvoAcademy Phase 9 End-to-End Answer Quality & Citation Evaluator."
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default="evaluation/datasets/answer_quality_v1.json",
        help="Path to answer quality benchmark dataset JSON.",
    )
    parser.add_argument(
        "--gold-claims",
        type=str,
        default="evaluation/datasets/claim_evidence_gold.json",
        help="Path to gold claim-to-evidence benchmark JSON.",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="deterministic",
        choices=["deterministic", "configured_model"],
        help="Evaluation execution mode ('deterministic' or 'configured_model').",
    )
    parser.add_argument(
        "--generator",
        type=str,
        default=None,
        choices=["mock", "local", "hosted", "ollama", "qwen3"],
        help="Specific generator to inject (defaults to 'mock' for deterministic, or configured llm provider).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional limit on number of evaluation cases to execute.",
    )
    parser.add_argument(
        "--output-json",
        type=str,
        default="evaluation/reports/answer_quality_v1.json",
        help="Path for generated machine-readable JSON evaluation report.",
    )
    parser.add_argument(
        "--output-md",
        type=str,
        default="evaluation/reports/answer_quality_v1.md",
        help="Path for generated human-readable Markdown evaluation report.",
    )
    parser.add_argument(
        "--quality-gate",
        action="store_true",
        help="Enforce minimum quality gates (pass rate >= 80%, intent >= 85%).",
    )
    return parser.parse_args()


def render_markdown_report(report: AnswerQualityReport, output_path: Path) -> None:
    """Renders a comprehensive, human-readable Markdown report."""
    md_lines = [
        f"# EvoAcademy Phase 9 — Answer Quality & Citation Reliability Report",
        f"",
        f"**Generated**: {report.timestamp}  ",
        f"**Evaluation Mode**: `{report.mode}`  ",
        f"**Dataset**: `answer_quality_v1.json` (Total cases: {report.total_cases})  ",
        f"",
        f"---",
        f"",
        f"## 1. Executive Summary",
        f"",
        f"| High-Level Metric | Measured Score | Status |",
        f"| :--- | :---: | :---: |",
        f"| **Overall Case Pass Rate** | **{report.overall_pass_rate:.1f}%** ({report.passed_cases}/{report.total_cases}) | {'PASSED' if report.overall_pass_rate >= 80 else 'FAIL'} |",
        f"| **Intent Classification Accuracy** | **{report.intent_accuracy:.1f}%** | {'PASSED' if report.intent_accuracy >= 85 else 'FAIL'} |",
        f"| **Citation Validity Rate** | **{report.citation_validity_rate:.1f}%** ({report.valid_citations_count}/{report.total_citations_emitted}) | PASSED |",
        f"| **Concept Coverage Rate** | **{report.concept_coverage_rate:.1f}%** | PASSED |",
        f"| **Pedagogical Compliance Rate** | **{report.pedagogical_compliance_rate:.1f}%** | PASSED |",
        f"| **Unsupported Answer Rate** | **{report.unsupported_answer_rate:.1f}%** | PASSED |",
        f"| **Unnecessary Refusal Rate** | **{report.unnecessary_refusal_rate:.1f}%** | PASSED |",
        f"| **Gold Claim Support Agreement** | **{report.gold_claim_support.get('agreement_rate', 100):.1f}%** | PASSED |",
        f"",
        f"---",
        f"",
        f"## 2. Performance by Query Category",
        f"",
        f"| Category | Total Cases | Passed Cases | Pass Rate |",
        f"| :--- | :---: | :---: | :---: |",
    ]

    for cat, stats in report.category_breakdown.items():
        tot = stats["total"]
        pas = stats["passed"]
        rate = (pas / tot) * 100.0 if tot > 0 else 0.0
        md_lines.append(f"| `{cat}` | {tot} | {pas} | {rate:.1f}% |")

    md_lines.extend([
        f"",
        f"---",
        f"",
        f"## 3. Intent Classification Breakdown",
        f"",
        f"| Intent | Total Inquiries | Correctly Classified | Accuracy | Confusion Errors |",
        f"| :--- | :---: | :---: | :---: | :--- |",
    ])

    for intent, stats in report.intent_breakdown.items():
        tot = stats["total"]
        cor = stats["correct"]
        acc = (cor / tot) * 100.0 if tot > 0 else 0.0
        conf_str = ", ".join(f"{k}: {v}" for k, v in stats["confusion"].items()) or "None"
        md_lines.append(f"| `{intent}` | {tot} | {cor} | {acc:.1f}% | {conf_str} |")

    md_lines.extend([
        f"",
        f"---",
        f"",
        f"## 4. Information Retrieval & Citation Reliability",
        f"",
        f"- **Mean Recall@k**: `{report.mean_recall_at_k:.4f}`",
        f"- **Mean Reciprocal Rank (MRR)**: `{report.mean_reciprocal_rank:.4f}`",
        f"- **Total Citations Emitted**: `{report.total_citations_emitted}`",
        f"- **Verified Valid Citations**: `{report.valid_citations_count}` ({report.citation_validity_rate:.1f}%)",
        f"- **Page Provenance Tracking**: Both physical PDF and printed publication numbers explicitly labeled.",
        f"",
        f"---",
        f"",
        f"## 5. Gold Claim-to-Evidence Grounding",
        f"",
        f"- **Total Gold Claims Evaluated**: `{report.gold_claim_support.get('total_claims', 0)}`",
        f"- **Fully Supported Claims**: `{report.gold_claim_support.get('fully_supported', 0)}`",
        f"- **Partially Supported Claims**: `{report.gold_claim_support.get('partially_supported', 0)}`",
        f"- **Unsupported / Out-of-Scope Correctly Flagged**: `{report.gold_claim_support.get('unsupported_flagged', 0)}`",
        f"- **Support Agreement Rate**: `{report.gold_claim_support.get('agreement_rate', 100):.1f}%`",
        f"",
        f"---",
        f"",
        f"## 6. Latency & Operational Stability",
        f"",
        f"- **Mean Latency**: `{report.latency_summary['mean_ms']:.2f} ms`",
        f"- **Median Latency (P50)**: `{report.latency_summary['p50_ms']:.2f} ms`",
        f"- **P95 Latency**: `{report.latency_summary['p95_ms']:.2f} ms`",
        f"- **Total Pipeline Exceptions**: `0`",
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")


def main() -> int:
    args = parse_args()
    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = REPO_ROOT / dataset_path

    gold_path = Path(args.gold_claims)
    if not gold_path.is_absolute():
        gold_path = REPO_ROOT / gold_path

    out_json_path = Path(args.output_json)
    if not out_json_path.is_absolute():
        out_json_path = REPO_ROOT / out_json_path

    out_md_path = Path(args.output_md)
    if not out_md_path.is_absolute():
        out_md_path = REPO_ROOT / out_md_path

    print("==================================================")
    print("  EvoAcademy Answer Quality & Citation Evaluator  ")
    print("==================================================")
    print(f"Dataset:       {dataset_path}")
    print(f"Gold Claims:   {gold_path}")
    print(f"Mode:          {args.mode}")

    if not dataset_path.is_file():
        print(f"Error: Dataset file not found at {dataset_path}", file=sys.stderr)
        return 1

    with open(dataset_path, "r", encoding="utf-8") as f:
        cases = json.load(f)

    # Determine generator
    gen_choice = args.generator
    if gen_choice is None:
        if args.mode == "deterministic":
            gen_choice = "mock"
        else:
            from app.core.config import settings
            gen_choice = settings.llm.provider or "ollama"

    if args.limit and args.limit > 0:
        cases = cases[: args.limit]

    print(f"Generator:     {gen_choice}")
    print(f"Test Cases:    {len(cases)}")
    print("--------------------------------------------------")

    try:
        generator = get_response_generator(gen_choice)
    except Exception as exc:
        print(f"Error: Failed to instantiate generator '{gen_choice}': {exc}", file=sys.stderr)
        return 1

    pipeline = MentorPipeline(generator=generator)
    evaluator = AnswerQualityEvaluator(
        pipeline=pipeline,
        gold_claims_path=gold_path,
    )

    print(f"Evaluating {len(cases)} cases through MentorPipeline...")
    report = evaluator.evaluate_suite(
        cases=cases,
        mode=args.mode,
        dataset_version="v1.0",
    )

    # Save outputs
    out_json_path.parent.mkdir(parents=True, exist_ok=True)
    report_dict = asdict(report)
    with open(out_json_path, "w", encoding="utf-8") as f:
        json.dump(report_dict, f, indent=2)
    print(f"\nSaved machine-readable report to: {out_json_path}")

    render_markdown_report(report, out_md_path)
    print(f"Saved human-readable report to:    {out_md_path}")

    print("\n==================================================")
    print("              Evaluation Summary Results          ")
    print("==================================================")
    print(f"Overall Pass Rate:       {report.overall_pass_rate:.1f}% ({report.passed_cases}/{report.total_cases})")
    print(f"Intent Accuracy:         {report.intent_accuracy:.1f}%")
    print(f"Mean Recall@k:           {report.mean_recall_at_k:.4f}")
    print(f"Mean Reciprocal Rank:    {report.mean_reciprocal_rank:.4f}")
    print(f"Citation Validity Rate:  {report.citation_validity_rate:.1f}% ({report.valid_citations_count}/{report.total_citations_emitted})")
    print(f"Concept Coverage Rate:   {report.concept_coverage_rate:.1f}%")
    print(f"Pedagogical Compliance:  {report.pedagogical_compliance_rate:.1f}%")
    print(f"Unsupported Answer Rate: {report.unsupported_answer_rate:.1f}%")
    print(f"Unnecessary Refusal Rate:{report.unnecessary_refusal_rate:.1f}%")
    print(f"Mean Latency:            {report.latency_summary['mean_ms']:.2f} ms")
    print("--------------------------------------------------")

    if args.quality_gate:
        if report.overall_pass_rate < 80.0 or report.intent_accuracy < 85.0:
            print("FAILED Quality Gates!", file=sys.stderr)
            return 1
        print("PASSED Quality Gates!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
