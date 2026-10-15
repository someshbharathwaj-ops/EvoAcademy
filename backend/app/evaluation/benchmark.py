"""Benchmark test runner module.

Executes test suites across benchmark question datasets to assess
system performance over time, detect regressions, and verify quality gates.
"""

from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import Any, Optional
import uuid

from app.evaluation.evaluator import BaseEvaluator, MentorEvaluator
from app.mentor.pipeline import MentorPipeline
from app.models.evaluation import (
    EvaluationCaseResult,
    EvaluationReport,
    QualityGateResult,
    RegressionDiff,
    TestCase,
)
from app.models.query import IntentType


# Phase 6 quality gates incorporating intent classification accuracy and macro-F1 targets
DEFAULT_QUALITY_GATES: dict[str, float] = {
    "intent_classification_accuracy": 0.90,
    "intent_macro_f1": 0.85,
    "factual_consistency_rate": 0.90,
    "pedagogical_alignment_rate": 0.90,
    "citation_validity_rate": 1.0,  # Strict zero-fabricated-citations requirement
    "code_safety_rate": 0.95,
    "overall_pass_rate": 0.85,
}


class BaseBenchmarkRunner(ABC):
    """Abstract interface for running benchmark evaluation suites."""

    @abstractmethod
    def run_benchmark(
        self,
        dataset_path: str | Path,
        **kwargs: Any,
    ) -> EvaluationReport:
        """Execute benchmark run against a dataset of test cases.

        Raises:
            NotImplementedError: Subclasses must implement run_benchmark.
        """
        raise NotImplementedError


class BenchmarkRunner(BaseBenchmarkRunner):
    """Orchestrates end-to-end benchmark execution on Evolutionary Algorithm questions."""

    def __init__(
        self,
        evaluator: Optional[BaseEvaluator] = None,
        pipeline: Optional[MentorPipeline] = None,
    ) -> None:
        self.evaluator = evaluator or MentorEvaluator()
        self.pipeline = pipeline or MentorPipeline()

    def load_dataset(self, dataset_path: str | Path) -> list[TestCase]:
        """Load and validate benchmark test cases from a JSON file.

        Args:
            dataset_path: Filesystem path to questions.json.

        Returns:
            List of validated TestCase instances.

        Raises:
            FileNotFoundError: If dataset_path does not exist.
            ValueError: If dataset JSON contains duplicate case IDs or invalid structure.
        """
        path = Path(dataset_path)
        if not path.exists():
            raise FileNotFoundError(f"Evaluation dataset not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        if not isinstance(raw_data, list):
            raise ValueError(f"Dataset root must be a JSON array, got {type(raw_data).__name__}")

        cases: list[TestCase] = []
        seen_ids: set[str] = set()

        for idx, item in enumerate(raw_data):
            if not isinstance(item, dict):
                raise ValueError(f"Dataset entry at index {idx} must be an object")

            test_case = TestCase(**item)
            if test_case.case_id in seen_ids:
                raise ValueError(f"Duplicate case_id detected: '{test_case.case_id}' at index {idx}")

            seen_ids.add(test_case.case_id)
            cases.append(test_case)

        return cases

    def run_benchmark(
        self,
        dataset_path: str | Path,
        filter_intent: Optional[str | IntentType] = None,
        filter_tag: Optional[str] = None,
        limit: Optional[int] = None,
        quality_gates: Optional[dict[str, float]] = None,
        run_id: Optional[str] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> EvaluationReport:
        """Executes the benchmark pipeline and compiles an aggregate EvaluationReport.

        Args:
            dataset_path: Path to questions.json dataset.
            filter_intent: Optional intent filter (e.g. 'WHAT_IS').
            filter_tag: Optional tag filter (e.g. 'operators').
            limit: Optional maximum number of cases to evaluate.
            quality_gates: Optional quality threshold dictionary.
            run_id: Optional custom run identifier.
            metadata: Optional execution environment details.

        Returns:
            Fully populated, machine-readable EvaluationReport.
        """
        cases = self.load_dataset(dataset_path)

        # Apply filtering
        if filter_intent:
            intent_str = filter_intent.value if hasattr(filter_intent, "value") else str(filter_intent)
            cases = [c for c in cases if (c.expected_intent.value if hasattr(c.expected_intent, "value") else str(c.expected_intent)) == intent_str]

        if filter_tag:
            cases = [c for c in cases if filter_tag in c.tags]

        if limit is not None and limit > 0:
            cases = cases[:limit]

        active_run_id = run_id or f"run-{uuid.uuid4().hex[:10]}"
        case_results: list[EvaluationCaseResult] = []
        failures: list[dict[str, Any]] = []

        for tc in cases:
            case_res = self.evaluator.evaluate_case(tc, self.pipeline)
            case_results.append(case_res)
            if not case_res.case_passed:
                failures.append({
                    "case_id": case_res.case_id,
                    "query": case_res.query,
                    "reasons": case_res.failure_reasons,
                })

        total = len(case_results)
        passed_count = sum(1 for cr in case_results if cr.case_passed)

        # Compute aggregate metrics
        intent_matches = sum(1 for cr in case_results if cr.intent_match)
        intent_accuracy = round(intent_matches / total, 4) if total > 0 else 0.0

        factual_clean = sum(1 for cr in case_results if not any(f.get("guardrail") == "factual" and f.get("severity") == "error" for f in cr.guardrail_findings))
        factual_rate = round(factual_clean / total, 4) if total > 0 else 0.0

        ped_clean = sum(1 for cr in case_results if cr.pedagogical_aligned)
        ped_rate = round(ped_clean / total, 4) if total > 0 else 0.0

        citation_clean = sum(1 for cr in case_results if cr.citation_validity)
        citation_rate = round(citation_clean / total, 4) if total > 0 else 0.0

        code_clean = sum(1 for cr in case_results if cr.code_syntax_valid)
        code_rate = round(code_clean / total, 4) if total > 0 else 0.0

        overall_pass_rate = round(passed_count / total, 4) if total > 0 else 0.0
        avg_latency = round(sum(cr.latency_ms for cr in case_results) / total, 2) if total > 0 else 0.0

        metrics_dict: dict[str, float] = {
            "intent_classification_accuracy": intent_accuracy,
            "factual_consistency_rate": factual_rate,
            "pedagogical_alignment_rate": ped_rate,
            "citation_validity_rate": citation_rate,
            "code_safety_rate": code_rate,
            "overall_pass_rate": overall_pass_rate,
            "avg_latency_ms": avg_latency,
        }

        # Per-intent metrics breakdown
        per_intent: dict[str, dict[str, float]] = {}
        for intent_type in IntentType:
            i_str = intent_type.value
            matching_cases = [cr for cr in case_results if (cr.expected_intent.value if hasattr(cr.expected_intent, "value") else str(cr.expected_intent)) == i_str]
            if matching_cases:
                i_total = len(matching_cases)
                i_intent_acc = sum(1 for cr in matching_cases if cr.intent_match) / i_total
                i_pass = sum(1 for cr in matching_cases if cr.case_passed) / i_total
                per_intent[i_str] = {
                    "total": float(i_total),
                    "intent_accuracy": round(i_intent_acc, 4),
                    "pass_rate": round(i_pass, 4),
                }

        # Per-difficulty metrics breakdown
        per_difficulty: dict[str, dict[str, float]] = {}
        for diff in ["beginner", "intermediate", "advanced"]:
            diff_cases = [cr for cr in case_results if cr.metadata.get("difficulty") == diff]
            if diff_cases:
                d_total = len(diff_cases)
                d_pass = sum(1 for cr in diff_cases if cr.case_passed) / d_total
                per_difficulty[diff] = {
                    "total": float(d_total),
                    "pass_rate": round(d_pass, 4),
                }

        from app.evaluation.intent_evaluator import evaluate_intent_classification
        intent_report = evaluate_intent_classification(cases, getattr(self.pipeline, "classifier", None))
        metrics_dict["intent_macro_f1"] = intent_report.macro_f1
        metrics_dict["intent_weighted_f1"] = intent_report.weighted_f1

        # Evaluate quality gates
        active_gates = quality_gates if quality_gates is not None else DEFAULT_QUALITY_GATES
        gate_results = self.check_quality_gates_from_metrics(metrics_dict, active_gates)
        all_gates_passed = all(g.passed for g in gate_results)

        report_meta = metadata or {}
        report_meta.update({
            "dataset_path": str(dataset_path),
            "generator": getattr(self.pipeline.generator, "__class__", type).__name__,
            "offline_mode": True,
        })

        return EvaluationReport(
            run_id=active_run_id,
            total_cases=total,
            passed_cases=passed_count,
            metrics=metrics_dict,
            per_intent_metrics=per_intent,
            per_difficulty_metrics=per_difficulty,
            quality_gates=gate_results,
            quality_gate_passed=all_gates_passed,
            failures=failures,
            case_results=case_results,
            intent_report=intent_report,
            metadata=report_meta,
            limitations=[
                "Deterministic mock generator response: does not reflect live fine-tuned model capability.",
                "Static syntax validation does not verify runtime algorithmic convergence.",
                "Reference answers reflect curated domain literature without double-blind human panel evaluation.",
            ],
        )

    def check_quality_gates_from_metrics(
        self,
        metrics: dict[str, float],
        quality_gates: Optional[dict[str, float]] = None,
    ) -> list[QualityGateResult]:
        """Evaluates metrics against configured quality thresholds."""
        active_gates = quality_gates if quality_gates is not None else DEFAULT_QUALITY_GATES
        gate_results: list[QualityGateResult] = []
        for gate_name, threshold in active_gates.items():
            measured = metrics.get(gate_name, 0.0)
            g_passed = measured >= threshold
            gate_results.append(
                QualityGateResult(
                    name=gate_name,
                    threshold=threshold,
                    actual_value=measured,
                    passed=g_passed,
                    description=f"Requires {gate_name} >= {threshold:.2f}",
                )
            )
        return gate_results

    def check_quality_gates(
        self,
        report: EvaluationReport,
        quality_gates: Optional[dict[str, float]] = None,
    ) -> list[QualityGateResult]:
        """Evaluates an EvaluationReport's metrics against configured quality thresholds."""
        return self.check_quality_gates_from_metrics(report.metrics, quality_gates)

    def compare_runs(
        self,
        current_report: EvaluationReport,
        baseline_report: EvaluationReport,
    ) -> RegressionDiff:
        """Compares a candidate evaluation run against an established baseline run.

        Args:
            current_report: Newly generated evaluation report.
            baseline_report: Established baseline evaluation report.

        Returns:
            RegressionDiff itemizing newly failing, newly passing, and metric deltas.
        """
        baseline_cases = {cr.case_id: cr.case_passed for cr in baseline_report.case_results}
        current_cases = {cr.case_id: cr.case_passed for cr in current_report.case_results}

        newly_failing: list[str] = []
        newly_passing: list[str] = []
        stable_passing: list[str] = []
        stable_failing: list[str] = []

        for cid, curr_pass in current_cases.items():
            if cid in baseline_cases:
                base_pass = baseline_cases[cid]
                if base_pass and not curr_pass:
                    newly_failing.append(cid)
                elif not base_pass and curr_pass:
                    newly_passing.append(cid)
                elif curr_pass:
                    stable_passing.append(cid)
                else:
                    stable_failing.append(cid)

        missing_cases = [cid for cid in baseline_cases if cid not in current_cases]
        new_cases = [cid for cid in current_cases if cid not in baseline_cases]

        # Compute metric deltas
        metric_deltas: dict[str, float] = {}
        for metric_name, current_val in current_report.metrics.items():
            base_val = baseline_report.metrics.get(metric_name)
            if base_val is not None:
                delta = round(current_val - base_val, 4)
                metric_deltas[metric_name] = delta

        has_regressions = len(newly_failing) > 0

        return RegressionDiff(
            baseline_run_id=baseline_report.run_id,
            current_run_id=current_report.run_id,
            newly_failing=newly_failing,
            newly_passing=newly_passing,
            stable_passing=stable_passing,
            stable_failing=stable_failing,
            missing_cases=missing_cases,
            new_cases=new_cases,
            metric_deltas=metric_deltas,
            has_regressions=has_regressions,
        )

    def save_report(
        self,
        report: EvaluationReport,
        output_dir: str | Path,
    ) -> Path:
        """Persists the evaluation report as a formatted JSON document.

        Args:
            report: EvaluationReport instance to save.
            output_dir: Directory where the report file will be placed.

        Returns:
            Path to the saved report file.
        """
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{report.run_id}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))
        return out_file
