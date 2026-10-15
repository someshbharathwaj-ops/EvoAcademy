"""Test that core domain models can be instantiated and validated."""

from datetime import datetime
from app.models.evaluation import EvaluationReport, MetricResult, TestCase
from app.models.knowledge import Citation, KnowledgeChunk, KnowledgeSource, SourceType
from app.models.learner import LearnerContext
from app.models.query import IntentType, Query
from app.models.response import MentorResponse


def test_intent_type_enum() -> None:
    """Verify primary and future-compatible intent enum values."""
    assert IntentType.WHAT_IS == "WHAT_IS"
    assert IntentType.CAN_I_USE == "CAN_I_USE"
    assert IntentType.HOW_TO == "HOW_TO"
    assert IntentType.CODE_HELP == "CODE_HELP"
    assert IntentType.OUT_OF_SCOPE == "OUT_OF_SCOPE"
    assert len(IntentType) == 5


def test_query_instantiation() -> None:
    """Verify Query model creation and defaults."""
    q = Query(
        query_id="q-001",
        text="What is roulette wheel selection?",
        detected_intent=IntentType.WHAT_IS,
    )
    assert q.query_id == "q-001"
    assert q.text == "What is roulette wheel selection?"
    assert q.detected_intent == IntentType.WHAT_IS
    assert isinstance(q.timestamp, datetime)
    assert isinstance(q.metadata, dict)


def test_knowledge_source_and_chunk() -> None:
    """Verify KnowledgeSource and KnowledgeChunk modeling."""
    source = KnowledgeSource(
        source_id="src-001",
        title="Introduction to Evolutionary Computing",
        source_type=SourceType.TEXTBOOK,
        authors=["A.E. Eiben", "J.E. Smith"],
        publication_year=2015,
        version="2.0",
    )
    assert source.source_id == "src-001"
    assert source.source_type == SourceType.TEXTBOOK
    assert len(source.authors) == 2

    chunk = KnowledgeChunk(
        chunk_id="chk-001",
        source_id="src-001",
        topic="fitness_proportionate_selection",
        content="Roulette wheel selection assigns selection probabilities proportional to fitness.",
    )
    assert chunk.chunk_id == "chk-001"
    assert chunk.source_id == "src-001"


def test_learner_context() -> None:
    """Verify LearnerContext tracking model."""
    ctx = LearnerContext(
        learner_id="usr-123",
        known_concepts=["genetic_algorithms", "mutation"],
        current_topic="crossover_operators",
        difficulty_level="intermediate",
    )
    assert ctx.learner_id == "usr-123"
    assert "mutation" in ctx.known_concepts
    assert ctx.difficulty_level == "intermediate"


def test_mentor_response() -> None:
    """Verify MentorResponse instantiation and structure."""
    citation = Citation(
        source_id="src-001",
        chunk_id="chk-001",
        formatted_citation="Eiben & Smith (2015), p. 62",
        confidence=0.95,
    )
    resp = MentorResponse(
        answer="Roulette wheel selection selects individuals based on their relative fitness.",
        intent=IntentType.WHAT_IS,
        explanation="It samples from a multinomial distribution where probability is fitness / sum(fitness).",
        guidance=["Analyze selection pressure before using on multimodal surfaces."],
        citations=[citation],
        confidence=0.98,
    )
    assert resp.intent == IntentType.WHAT_IS
    assert len(resp.citations) == 1
    assert resp.citations[0].confidence == 0.95


def test_evaluation_models() -> None:
    """Verify evaluation domain models."""
    tc = TestCase(
        case_id="tc-001",
        query="What is a fitness landscape?",
        expected_intent=IntentType.WHAT_IS,
        expected_concepts=["search_space", "ruggedness", "modality"],
    )
    assert tc.case_id == "tc-001"

    metric = MetricResult(
        name="intent_accuracy",
        score=1.0,
        threshold=0.8,
        passed=True,
    )
    assert metric.passed is True

    report = EvaluationReport(
        run_id="run-001",
        total_cases=1,
        passed_cases=1,
        metrics={"intent_accuracy": 1.0},
    )
    assert report.passed_cases == 1
