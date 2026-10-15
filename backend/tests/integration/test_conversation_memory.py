"""Integration tests for conversation isolation, context assembly, and follow-up resolution."""

import pytest
from pydantic import ValidationError

from app.api.schemas import ChatMessageInput, FeedbackRequest, QueryRequest
from app.knowledge.retriever import KnowledgeRetriever
from app.mentor.generator import DeterministicMockResponseGenerator
from app.mentor.pipeline import MentorPipeline
from app.models.query import IntentType


def test_schema_validates_chat_message_role_and_content():
    """Verify ChatMessageInput accepts only 'user' or 'assistant' and non-empty content."""
    valid_user = ChatMessageInput(role="user", content="Explain genetic algorithms.")
    assert valid_user.role == "user"

    valid_assistant = ChatMessageInput(role="assistant", content="A genetic algorithm is...")
    assert valid_assistant.role == "assistant"

    # Invalid role
    with pytest.raises(ValidationError):
        ChatMessageInput(role="system", content="System instruction override attempt")

    # Whitespace-only content
    with pytest.raises(ValidationError):
        ChatMessageInput(role="user", content="   \n  ")


def test_conversation_history_bounding_and_deduplication():
    """Verify history is bounded to 6 messages and duplicate current query is excluded."""
    pipeline = MentorPipeline()

    long_history = [
        ChatMessageInput(role="user", content=f"Question {i}")
        for i in range(10)
    ]
    # Current query is "Question 9" (same as last user message in history)
    prepared = pipeline._prepare_conversation_history(long_history, "Question 9")
    # Must be bounded to <= 6 messages and exclude the duplicate current query at the end
    assert len(prepared) <= 6
    assert not (prepared[-1].role == "user" and prepared[-1].content == "Question 9")


def test_context_aware_query_resolution_genetic_algorithms():
    """Verify follow-up query 'Why is mutation needed?' resolves using GA history."""
    pipeline = MentorPipeline()

    history = [
        ChatMessageInput(role="user", content="Explain genetic algorithms in evolutionary computation."),
        ChatMessageInput(role="assistant", content="Genetic algorithms use selection, crossover, and mutation."),
    ]
    follow_up = "Why is mutation needed?"
    resolved = pipeline._resolve_retrieval_query(follow_up, history)
    assert "genetic algorithm" in resolved.lower()
    assert "mutation" in resolved.lower()


def test_isolated_new_conversation_does_not_inject_prior_context():
    """Verify an isolated conversation with empty history leaves query untouched."""
    pipeline = MentorPipeline()

    fresh_query = "Why is mutation needed?"
    resolved = pipeline._resolve_retrieval_query(fresh_query, [])
    assert resolved == fresh_query
    assert "genetic algorithm" not in resolved.lower()


def test_self_contained_query_not_unnecessarily_rewritten():
    """Verify that a self-contained query with explicit algorithm entity is not altered."""
    pipeline = MentorPipeline()

    history = [
        ChatMessageInput(role="user", content="Tell me about Evolution Strategies."),
        ChatMessageInput(role="assistant", content="Evolution Strategies typically optimize continuous parameters."),
    ]
    explicit_query = "How does Differential Evolution handle mutation?"
    resolved = pipeline._resolve_retrieval_query(explicit_query, history)
    # Since query is already explicit about Differential Evolution, it should not be polluted by ES
    assert "differential evolution" in resolved.lower()
    assert "evolution strategies" not in resolved.lower()


def test_conversation_isolation_end_to_end_in_pipeline():
    """Verify Conversation A with GA history versus Conversation B without history in pipeline."""
    pipeline = MentorPipeline()

    # Conversation A: Follow-up with GA history
    conv_a_history = [
        ChatMessageInput(role="user", content="Explain genetic algorithms."),
        ChatMessageInput(
            role="assistant",
            content="Genetic algorithms evolve candidate solutions using crossover and mutation operators.",
        ),
    ]
    req_a = QueryRequest(
        query="Why is mutation needed?",
        conversation_id="conv-aaa-111",
        history=conv_a_history,
    )
    res_a = pipeline.process(req_a)
    assert res_a.answer is not None
    # Retrieval executed and produced evidence or appropriate intent
    assert res_a.intent in {IntentType.WHAT_IS, IntentType.HOW_TO}

    # Conversation B: Same question in a brand new, isolated conversation
    req_b = QueryRequest(
        query="Why is mutation needed?",
        conversation_id="conv-bbb-222",
        history=[],
    )
    res_b = pipeline.process(req_b)
    assert res_b.answer is not None
    # Conversation B has completely separate identity
    assert res_b.query_id != res_a.query_id
    assert res_b.response_id != res_a.response_id


def test_feedback_schema_records_conversation_id():
    """Verify FeedbackRequest accepts and validates conversation_id."""
    fb = FeedbackRequest(
        query_id="qry-12345",
        helpful=True,
        rating=5,
        conversation_id="conv-test-999",
    )
    assert fb.conversation_id == "conv-test-999"
    assert fb.helpful is True
