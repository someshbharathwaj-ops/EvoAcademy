"""Unit tests for regression comparison and quality gates."""
import pytest
from datetime import datetime, timezone
from app.models.evaluation import EvaluationReport, EvaluationCaseResult, QualityGateResult
from app.evaluation.benchmark import BenchmarkRunner


from app.models.query import IntentType


def _make_report(
    run_id: str,
    results: list[tuple[str, bool]],
    metric_aggregates: dict[str, float] | None = None,
) -> EvaluationReport:
    case_results = [
        EvaluationCaseResult(
            case_id=cid,
            query="test query",
            expected_intent=IntentType.WHAT_IS,
            predicted_intent=IntentType.WHAT_IS,
            intent_match=True,
            case_passed=passed,
        )
        for cid, passed in results
    ]
    passed_count = sum(1 for _, p in results if p)
    total = len(results)
    pass_rate = passed_count / total if total > 0 else 0.0

    aggs = metric_aggregates or {
        "intent_classification_accuracy": pass_rate,
        "overall_pass_rate": pass_rate,
        "factual_consistency_rate": 1.0,
        "pedagogical_alignment_rate": 1.0,
        "citation_validity_rate": 1.0,
        "code_safety_rate": 1.0,
    }

    return EvaluationReport(
        run_id=run_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        total_cases=total,
        passed_cases=passed_count,
        metrics=aggs,
        case_results=case_results,
    )


def test_compare_runs_no_regressions():
    baseline = _make_report("base", [("c1", True), ("c2", False), ("c3", True)])
    candidate = _make_report("cand", [("c1", True), ("c2", False), ("c3", True)])

    runner = BenchmarkRunner()
    diff = runner.compare_runs(candidate, baseline)

    assert diff.newly_failing == []
    assert diff.newly_passing == []
    assert diff.missing_cases == []
    assert diff.new_cases == []


def test_compare_runs_with_regressions_and_improvements():
    baseline = _make_report("base", [("c1", True), ("c2", False), ("c3", True)])
    candidate = _make_report("cand", [("c1", False), ("c2", True), ("c3", True)])

    runner = BenchmarkRunner()
    diff = runner.compare_runs(candidate, baseline)

    assert diff.newly_failing == ["c1"]
    assert diff.newly_passing == ["c2"]


def test_compare_runs_with_new_and_missing_cases():
    baseline = _make_report("base", [("c1", True), ("c2", True)])
    candidate = _make_report("cand", [("c1", True), ("c3", True)])

    runner = BenchmarkRunner()
    diff = runner.compare_runs(candidate, baseline)

    assert diff.missing_cases == ["c2"]
    assert diff.new_cases == ["c3"]


def test_quality_gates_pass():
    runner = BenchmarkRunner()
    report = _make_report("qg-pass", [("c1", True)], metric_aggregates={
        "intent_classification_accuracy": 0.85,
        "factual_consistency_rate": 0.95,
        "pedagogical_alignment_rate": 0.95,
        "citation_validity_rate": 1.0,
        "code_safety_rate": 1.0,
        "overall_pass_rate": 0.80,
    })

    gates = {
        "intent_classification_accuracy": 0.75,
        "overall_pass_rate": 0.70,
    }

    results = runner.check_quality_gates(report, gates)
    assert all(r.passed for r in results)


def test_quality_gates_fail():
    runner = BenchmarkRunner()
    report = _make_report("qg-fail", [("c1", False)], metric_aggregates={
        "intent_classification_accuracy": 0.50,
        "overall_pass_rate": 0.50,
    })

    gates = {
        "intent_classification_accuracy": 0.75,
        "overall_pass_rate": 0.70,
    }

    results = runner.check_quality_gates(report, gates)
    assert any(not r.passed for r in results)
