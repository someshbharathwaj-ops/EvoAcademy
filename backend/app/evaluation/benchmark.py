"""Benchmark test runner module.

Executes test suites across benchmark question datasets to assess
system performance over time and prevent regressions.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from app.evaluation.evaluator import BaseEvaluator
from app.models.evaluation import EvaluationReport, TestCase


class BaseBenchmarkRunner(ABC):
    """Abstract interface for running benchmark evaluation suites."""

    @abstractmethod
    def run_benchmark(self, dataset_path: str | Path) -> EvaluationReport:
        """Execute benchmark run against a dataset of test cases.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class BenchmarkRunner(BaseBenchmarkRunner):
    """Orchestrates end-to-end benchmark execution on Evolutionary Algorithm questions.

    Implementation intentionally deferred.
    """

    def __init__(self, evaluator: Optional[BaseEvaluator] = None) -> None:
        self.evaluator = evaluator

    def load_dataset(self, dataset_path: str | Path) -> list[TestCase]:
        """Load test cases from a JSON benchmark dataset."""
        # TODO: Implement dataset loader in Phase 5
        raise NotImplementedError("Dataset loading is deferred to Phase 5.")

    def run_benchmark(self, dataset_path: str | Path) -> EvaluationReport:
        """Runs the benchmark pipeline and compiles an aggregate EvaluationReport.

        TODO: Implement benchmark suite execution in Phase 5.

        Raises:
            NotImplementedError: Benchmark runner is deferred to Phase 5.
        """
        raise NotImplementedError("Benchmark execution is intentionally deferred to Phase 5.")
