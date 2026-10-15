"""Unit tests for pluggable response generator architecture (Phase 6)."""

import pytest
from app.core.exceptions import ModelUnavailableError
from app.knowledge.evidence_assessor import EvidenceSufficiency
from app.mentor.generator import (
    BaseResponseGenerator,
    DeterministicMockResponseGenerator,
    HostedStubResponseGenerator,
    LocalModelResponseGenerator,
    MockResponseGenerator,
    get_response_generator,
)
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType
from app.models.response import ConfidenceLevel


@pytest.fixture
def sample_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="chunk_1",
        source_id="crossover_guide",
        source_title="Crossover Operators in Genetic Algorithms",
        content="Single-point crossover selects a single crossover point on both parents.",
        section="Operators",
    )


def test_get_response_generator_mock() -> None:
    generator = get_response_generator("mock")
    assert isinstance(generator, DeterministicMockResponseGenerator)
    assert isinstance(generator, BaseResponseGenerator)


def test_get_response_generator_local() -> None:
    generator = get_response_generator("local", model_id="test-model")
    assert isinstance(generator, LocalModelResponseGenerator)
    assert generator.model_id == "test-model"


def test_get_response_generator_hosted() -> None:
    generator = get_response_generator("hosted")
    assert isinstance(generator, HostedStubResponseGenerator)


def test_get_response_generator_invalid() -> None:
    with pytest.raises(ValueError, match="Unsupported generator provider"):
        get_response_generator("unknown_provider")


def test_mock_response_generator_output(sample_chunk: KnowledgeChunk) -> None:
    generator = MockResponseGenerator()
    response = generator.generate(
        query_text="Explain crossover operators",
        intent=IntentType.WHAT_IS,
        evidence=[sample_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        confidence=ConfidenceLevel.HIGH,
    )
    assert response is not None
    assert len(response.answer) > 0
    assert response.is_mock is True
    assert len(response.sections) > 0


def test_local_model_generator_lazy_loading_and_offline() -> None:
    # Instantiating LocalModelResponseGenerator must be fast, offline, and not load weights immediately
    generator = LocalModelResponseGenerator(model_id="google/gemma-2b-it")
    assert not generator._is_loaded


def test_local_model_generator_unavailable_error(sample_chunk: KnowledgeChunk) -> None:
    generator = LocalModelResponseGenerator(model_id="non-existent/dummy-model")
    # Calling generate should attempt to load and fail with actionable ModelUnavailableError
    with pytest.raises(ModelUnavailableError) as exc_info:
        generator.generate(
            query_text="Explain crossover",
            intent=IntentType.WHAT_IS,
            evidence=[sample_chunk],
            sufficiency=EvidenceSufficiency.STRONG,
            confidence=ConfidenceLevel.HIGH,
        )
    assert "unavailable" in str(exc_info.value).lower()


def test_hosted_stub_generator_unavailable_error(sample_chunk: KnowledgeChunk) -> None:
    generator = HostedStubResponseGenerator()
    with pytest.raises(ModelUnavailableError) as exc_info:
        generator.generate(
            query_text="Explain crossover",
            intent=IntentType.WHAT_IS,
            evidence=[sample_chunk],
            sufficiency=EvidenceSufficiency.STRONG,
            confidence=ConfidenceLevel.HIGH,
        )
    assert "disabled in phase 6" in str(exc_info.value).lower()
