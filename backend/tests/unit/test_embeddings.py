"""Unit tests for embedding providers, dimensions, and factory behavior."""

import math
import pytest
from app.core.exceptions import LLMProviderError
from app.llm.provider import (
    DeterministicMockEmbeddingProvider,
    LLMProviderFactory,
    PlaceholderEmbeddingProvider,
)


def test_deterministic_mock_embedding_provider_properties() -> None:
    """Ensure mock provider produces L2-normalized vectors of expected dimension."""
    provider = DeterministicMockEmbeddingProvider(dimension=384)

    text1 = "Genetic Algorithms rely on selection, crossover, and mutation."
    vec1 = provider.embed_text(text1)

    assert len(vec1) == 384
    # Verify L2 normalization (sum of squares is ~1.0)
    norm = math.sqrt(sum(x * x for x in vec1))
    assert pytest.approx(norm, rel=1e-4) == 1.0

    # Determinism: same input produces exact same vector
    vec1_repeat = provider.embed_text(text1)
    assert vec1 == vec1_repeat

    # Distinct inputs produce distinct vectors
    text2 = "Covariance Matrix Adaptation Evolution Strategy (CMA-ES)."
    vec2 = provider.embed_text(text2)
    assert vec1 != vec2


def test_deterministic_mock_batch_embedding() -> None:
    """Ensure batch embedding matches individual sequential embeddings."""
    provider = DeterministicMockEmbeddingProvider(dimension=128)
    texts = [
        "First evolutionary statement.",
        "Second evolutionary statement.",
        "Third evolutionary statement.",
    ]
    batch_vecs = provider.embed_batch(texts)
    assert len(batch_vecs) == 3

    for text, vec in zip(texts, batch_vecs):
        assert len(vec) == 128
        assert vec == provider.embed_text(text)


def test_mock_embedding_empty_text() -> None:
    """Ensure empty string returns zero vector."""
    provider = DeterministicMockEmbeddingProvider(dimension=64)
    vec = provider.embed_text("")
    assert len(vec) == 64
    assert all(v == 0.0 for v in vec)


def test_embedding_factory_creation() -> None:
    """Ensure factory creates appropriate provider variants."""
    # Mock / deterministic provider
    mock_prov = LLMProviderFactory.create_embedding_provider("mock", dimension=256)
    assert isinstance(mock_prov, DeterministicMockEmbeddingProvider)
    assert mock_prov.dimension == 256

    # Placeholder provider
    stub_prov = LLMProviderFactory.create_embedding_provider("placeholder")
    assert isinstance(stub_prov, PlaceholderEmbeddingProvider)
    with pytest.raises(NotImplementedError):
        stub_prov.embed_text("test")

    # Unsupported provider raises LLMProviderError
    with pytest.raises(LLMProviderError, match="not recognized"):
        LLMProviderFactory.create_embedding_provider("unsupported-vendor")
