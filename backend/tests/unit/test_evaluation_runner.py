"""Unit tests for BenchmarkRunner and MentorEvaluator."""
import json
from pathlib import Path
import pytest
from app.models.evaluation import TestCase
from app.models.query import IntentType
from app.evaluation.benchmark import BenchmarkRunner
from app.evaluation.evaluator import MentorEvaluator
from app.mentor.pipeline import MentorPipeline


@pytest.fixture
def pipeline():
    return MentorPipeline()


@pytest.fixture
def sample_dataset_path(tmp_path: Path) -> Path:
    data = [
        {
            "id": "case-1",
            "query": "What is CMA-ES?",
            "expected_intent": "WHAT_IS",
            "difficulty": "beginner",
            "topic": "evolution_strategies",
            "tags": ["cma_es", "core"],
        },
        {
            "id": "case-2",
            "query": "How to implement tournament selection?",
            "expected_intent": "HOW_TO",
            "difficulty": "intermediate",
            "topic": "genetic_algorithms",
            "tags": ["selection", "implementation"],
        },
        {
            "id": "case-3",
            "query": "What is the stock price of Apple?",
            "expected_intent": "OUT_OF_SCOPE",
            "difficulty": "beginner",
            "topic": "general",
            "tags": ["out_of_scope"],
        },
    ]
    file_path = tmp_path / "test_dataset.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return file_path


def test_mentor_evaluator_single_case(pipeline: MentorPipeline):
    evaluator = MentorEvaluator()
    tc = TestCase(
        id="case-eval-test",
        query="What is genetic algorithm mutation?",
        expected_intent=IntentType.WHAT_IS,
        difficulty="beginner",
        topic="genetic_algorithms",
        tags=["core"],
    )

    case_result = evaluator.evaluate_case(tc, pipeline=pipeline)
    assert case_result.case_id == "case-eval-test"
    assert case_result.predicted_intent is not None
    assert case_result.latency_ms >= 0.0
    assert case_result.expected_intent == IntentType.WHAT_IS


def test_benchmark_runner_filtering_intent(sample_dataset_path: Path, pipeline: MentorPipeline):
    runner = BenchmarkRunner(pipeline=pipeline)
    report = runner.run_benchmark(sample_dataset_path, filter_intent="WHAT_IS")
    assert report.total_cases == 1
    assert report.case_results[0].case_id == "case-1"


def test_benchmark_runner_filtering_tag(sample_dataset_path: Path, pipeline: MentorPipeline):
    runner = BenchmarkRunner(pipeline=pipeline)
    report = runner.run_benchmark(sample_dataset_path, filter_tag="selection")
    assert report.total_cases == 1
    assert report.case_results[0].case_id == "case-2"


def test_benchmark_runner_limit(sample_dataset_path: Path, pipeline: MentorPipeline):
    runner = BenchmarkRunner(pipeline=pipeline)
    report = runner.run_benchmark(sample_dataset_path, limit=2)
    assert report.total_cases == 2


def test_benchmark_runner_run_and_save(sample_dataset_path: Path, pipeline: MentorPipeline, tmp_path: Path):
    runner = BenchmarkRunner(pipeline=pipeline)
    report = runner.run_benchmark(sample_dataset_path)
    assert report.total_cases == 3
    assert len(report.case_results) == 3
    assert report.passed_cases >= 0

    saved_file = runner.save_report(report, tmp_path)
    assert saved_file.exists()
