"""Integration tests for the mentor orchestration pipeline."""

from app.mentor.mentor import EvolutionaryMentor
from app.models.query import IntentType, Query


def test_mentor_orchestrator_initialization() -> None:
    """Verify that EvolutionaryMentor processes queries through the pipeline."""
    mentor = EvolutionaryMentor(
        router=None,
        retriever=None,
        strategy=None,
        guardrails=[],
        llm_provider=None,
    )
    assert mentor is not None

    query = Query(query_id="int-001", text="What is selection pressure in genetic algorithms?")
    response = mentor.mentor(query)
    assert response is not None
    assert response.intent == IntentType.WHAT_IS
    assert len(response.answer) > 0
    assert len(response.guidance) > 0
    assert response.metadata.get("is_mock") is True
