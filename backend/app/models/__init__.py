"""Domain models for Evolutionary Algorithm Mentor Surrogate.

Provides typed models for queries, intents, knowledge artifacts,
learner contexts, mentor responses, and evaluation benchmarks.
"""

from app.models.evaluation import EvaluationReport, MetricResult, TestCase
from app.models.knowledge import Citation, KnowledgeChunk, KnowledgeSource, SourceType
from app.models.learner import LearnerContext
from app.models.query import IntentType, Query
from app.models.response import MentorResponse

__all__ = [
    "IntentType",
    "Query",
    "LearnerContext",
    "KnowledgeSource",
    "KnowledgeChunk",
    "SourceType",
    "Citation",
    "MentorResponse",
    "MetricResult",
    "TestCase",
    "EvaluationReport",
]
