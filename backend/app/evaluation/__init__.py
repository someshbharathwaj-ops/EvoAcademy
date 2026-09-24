"""Evaluation package providing benchmarking and metric calculation."""

from app.evaluation.benchmark import BaseBenchmarkRunner, BenchmarkRunner
from app.evaluation.evaluator import BaseEvaluator, MentorEvaluator
from app.evaluation.metrics import (
    BaseMetric,
    CodeCorrectnessMetric,
    FactualCorrectnessMetric,
    GroundingCitationMetric,
    IntentAccuracyMetric,
    PedagogicalQualityMetric,
)

__all__ = [
    "BaseEvaluator",
    "MentorEvaluator",
    "BaseBenchmarkRunner",
    "BenchmarkRunner",
    "BaseMetric",
    "IntentAccuracyMetric",
    "FactualCorrectnessMetric",
    "PedagogicalQualityMetric",
    "GroundingCitationMetric",
    "CodeCorrectnessMetric",
]
