"""Provider registry and factory for pluggable LLM and embedding backends.

Enables seamless swapping between local runtimes (e.g. Ollama, llama.cpp, vLLM)
and hosted APIs without modifying higher-level mentor logic.
"""

from typing import Any, Optional

from app.core.exceptions import LLMProviderError
from app.llm.base import (
    BaseEmbeddingProvider,
    BaseLLMProvider,
    LLMMessage,
    LLMResponse,
)


class PlaceholderLLMProvider(BaseLLMProvider):
    """Stub LLM provider for testing and initial repository validation."""

    def __init__(self, model_name: str = "placeholder-model") -> None:
        self.model_name = model_name

    def generate(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> LLMResponse:
        # Intentionally deferred placeholder
        raise NotImplementedError("LLM generation is intentionally deferred to Phase 3.")


class PlaceholderEmbeddingProvider(BaseEmbeddingProvider):
    """Stub embedding provider for testing and initial repository validation."""

    def __init__(self, model_name: str = "placeholder-embedder", dimension: int = 1536) -> None:
        self.model_name = model_name
        self.dimension = dimension

    def embed_text(self, text: str) -> list[float]:
        # Intentionally deferred placeholder
        raise NotImplementedError("Embedding generation is intentionally deferred to Phase 2.")

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        # Intentionally deferred placeholder
        raise NotImplementedError("Batch embedding generation is intentionally deferred to Phase 2.")


class LLMProviderFactory:
    """Factory for instantiating LLM and embedding providers dynamically."""

    @staticmethod
    def create_llm_provider(
        provider_name: str = "placeholder",
        model_name: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseLLMProvider:
        """Instantiate an LLM provider based on provider name.

        Args:
            provider_name: Provider identifier (e.g., 'openai', 'anthropic', 'ollama', 'placeholder').
            model_name: Optional specific model name.
            kwargs: Provider credentials and connection endpoints.

        Returns:
            Configured BaseLLMProvider instance.
        """
        provider_key = provider_name.lower().strip()
        if provider_key in {"placeholder", "stub", "mock"}:
            return PlaceholderLLMProvider(model_name=model_name or "placeholder-model")

        # Future provider implementations (e.g. local or hosted) will be registered here.
        raise LLMProviderError(
            f"Provider '{provider_name}' is not yet implemented. "
            "Model provider integration is deferred to Phase 3."
        )

    @staticmethod
    def create_embedding_provider(
        provider_name: str = "placeholder",
        model_name: Optional[str] = None,
        **kwargs: Any,
    ) -> BaseEmbeddingProvider:
        """Instantiate an embedding provider based on provider name."""
        provider_key = provider_name.lower().strip()
        if provider_key in {"placeholder", "stub", "mock"}:
            return PlaceholderEmbeddingProvider(model_name=model_name or "placeholder-embedder")

        raise LLMProviderError(
            f"Embedding provider '{provider_name}' is not yet implemented. "
            "Embedding provider integration is deferred to Phase 2."
        )
