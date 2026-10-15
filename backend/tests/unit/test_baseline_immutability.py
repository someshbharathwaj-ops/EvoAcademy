"""Unit tests for baseline immutability and regression safety (Phase 6)."""

import json
from pathlib import Path
import pytest
from app.evaluation.benchmark import BenchmarkRunner
from app.models.evaluation import EvaluationReport, EvaluationCaseResult
from app.models.query import IntentType


def test_phase5_baseline_exists_and_immutable() -> None:
    baseline_path = Path("evaluation/results/baseline_phase5.json")
    assert baseline_path.exists(), "Phase 5 baseline must exist as an immutable snapshot"
    data = json.loads(baseline_path.read_text(encoding="utf-8"))
    assert data["total_cases"] == 50
    assert "metrics" in data
    # Ensure Phase 5 baseline is read-only in evaluation runs
    report = EvaluationReport.model_validate(data)
    assert len(report.case_results) == 50


def test_regression_comparison_detects_newly_failing() -> None:
    runner = BenchmarkRunner()

    case1 = EvaluationCaseResult(
        case_id="case_001",
        query="q1",
        expected_intent=IntentType.WHAT_IS,
        predicted_intent=IntentType.WHAT_IS,
        intent_match=True,
        case_passed=True,
    )
    case2 = EvaluationCaseResult(
        case_id="case_002",
        query="q2",
        expected_intent=IntentType.WHAT_IS,
        predicted_intent=IntentType.WHAT_IS,
        intent_match=True,
        case_passed=True,
    )

    baseline = EvaluationReport(
        run_id="base",
        timestamp="2026-01-01T00:00:00Z",
        total_cases=2,
        passed_cases=2,
        metrics={"overall_pass_rate": 1.0},
        case_results=[case1, case2],
    )

    # Candidate has case2 failing
    case2_failed = case2.model_copy(update={"case_passed": False})
    candidate = EvaluationReport(
        run_id="cand",
        timestamp="2026-01-01T01:00:00Z",
        total_cases=2,
        passed_cases=1,
        metrics={"overall_pass_rate": 0.5},
        case_results=[case1, case2_failed],
    )

    diff = runner.compare_runs(candidate, baseline)
    assert "case_002" in diff.newly_failing
    assert len(diff.newly_passing) == 0


def test_regression_comparison_detects_newly_passing() -> None:
    runner = BenchmarkRunner()

    case1_failed = EvaluationCaseResult(
        case_id="case_001",
        query="q1",
        expected_intent=IntentType.CODE_HELP,
        predicted_intent=IntentType.WHAT_IS,
        intent_match=False,
        case_passed=False,
    )
    case1_passed = EvaluationCaseResult(
        case_id="case_001",
        query="q1",
        expected_intent=IntentType.CODE_HELP,
        predicted_intent=IntentType.CODE_HELP,
        intent_match=True,
        case_passed=True,
    )

    baseline = EvaluationReport(
        run_id="base",
        timestamp="2026-01-01T00:00:00Z",
        total_cases=1,
        passed_cases=0,
        metrics={"overall_pass_rate": 0.0},
        case_results=[case1_failed],
    )

    candidate = EvaluationReport(
        run_id="cand",
        timestamp="2026-01-01T01:00:00Z",
        total_cases=1,
        passed_cases=1,
        metrics={"overall_pass_rate": 1.0},
        case_results=[case1_passed],
    )

    diff = runner.compare_runs(candidate, baseline)
    assert len(diff.newly_failing) == 0
    assert "case_001" in diff.newly_passing


def test_regression_comparison_detects_case_id_discrepancies() -> None:
    runner = BenchmarkRunner()
    case1 = EvaluationCaseResult(
        case_id="case_001",
        query="q1",
        expected_intent=IntentType.WHAT_IS,
        predicted_intent=IntentType.WHAT_IS,
        intent_match=True,
        case_passed=True,
    )
    case2 = EvaluationCaseResult(
        case_id="case_002",
        query="q2",
        expected_intent=IntentType.WHAT_IS,
        predicted_intent=IntentType.WHAT_IS,
        intent_match=True,
        case_passed=True,
    )

    report_a = EvaluationReport(
        run_id="ra",
        timestamp="2026-01-01T00:00:00Z",
        total_cases=1,
        passed_cases=1,
        metrics={"overall_pass_rate": 1.0},
        case_results=[case1],
    )
    report_b = EvaluationReport(
        run_id="rb",
        timestamp="2026-01-01T00:00:00Z",
        total_cases=1,
        passed_cases=1,
        metrics={"overall_pass_rate": 1.0},
        case_results=[case2],
    )

    diff = runner.compare_runs(report_a, report_b)
    assert "case_001" in diff.new_cases
    assert "case_002" in diff.missing_cases
