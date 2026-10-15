"""Provider registry and factory for pluggable LLM and embedding backends.

Enables seamless swapping between local runtimes (e.g. Ollama, llama.cpp, vLLM)
and hosted APIs without modifying higher-level mentor logic.
"""

import hashlib
import math
import random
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

    def __init__(self, model_name: str = "placeholder-embedder", dimension: int = 384) -> None:
        self.model_name = model_name
        self.dimension = dimension

    def embed_text(self, text: str) -> list[float]:
        # Intentionally deferred placeholder
        raise NotImplementedError("Embedding generation is intentionally deferred to Phase 2.")

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        # Intentionally deferred placeholder
        raise NotImplementedError("Batch embedding generation is intentionally deferred to Phase 2.")


class DeterministicMockEmbeddingProvider(BaseEmbeddingProvider):
    """Deterministic, CPU-only mock embedding provider for reproducible unit tests.

    Generates L2-normalized pseudo-random float vectors derived deterministically
    from the SHA-256 hash of the input text. Requires zero network access, zero GPU,
    and zero third-party ML dependencies.
    """

    def __init__(self, model_name: str = "mock-embedder", dimension: int = 384) -> None:
        self.model_name = model_name
        self.dimension = dimension

    def _generate_vector(self, text: str) -> list[float]:
        if not text:
            return [0.0] * self.dimension
        # Derive a 64-bit seed from the text's SHA256 digest
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        seed = int(digest[:16], 16)
        rng = random.Random(seed)
        raw = [rng.uniform(-1.0, 1.0) for _ in range(self.dimension)]
        norm = math.sqrt(sum(x * x for x in raw))
        if norm > 0.0:
            return [x / norm for x in raw]
        return raw

    def embed_text(self, text: str) -> list[float]:
        vec = self._generate_vector(text)
        if len(vec) != self.dimension:
            raise ValueError(
                f"Generated embedding dimension {len(vec)} does not match expected {self.dimension}."
            )
        return vec

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_text(t) for t in texts]


class LocalSentenceTransformerEmbeddingProvider(BaseEmbeddingProvider):
    """Local embedding provider using sentence-transformers on CPU.

    Features:
    - Lazy loading: Model is not loaded or downloaded on module import.
    - CPU-optimized: Defaults to CPU inference.
    - Dimension validation: Rejects vectors that do not match expected dimension.
    - Batched embedding: Uses internal batching for efficient throughput.
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        dimension: int = 384,
        device: str = "cpu",
    ) -> None:
        self.model_name = model_name
        self.dimension = dimension
        self.device = device
        self._model: Any = None

    def _get_model(self) -> Any:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(self.model_name, device=self.device)
            except Exception as exc:
                raise LLMProviderError(
                    f"Failed to load sentence-transformers model '{self.model_name}' on device '{self.device}': {exc}. "
                    "Ensure sentence-transformers is installed and internet connectivity is available for initial download."
                ) from exc
        return self._model

    def embed_text(self, text: str) -> list[float]:
        if not text:
            return [0.0] * self.dimension

        model = self._get_model()
        vec = model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
        vec_list = [float(v) for v in vec.tolist()]
        if len(vec_list) != self.dimension:
            raise ValueError(
                f"Generated embedding dimension {len(vec_list)} does not match expected {self.dimension}."
            )
        return vec_list

    def embed_batch(self, texts: list[str], batch_size: int = 32) -> list[list[float]]:
        if not texts:
            return []

        model = self._get_model()
        vecs = model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        result: list[list[float]] = []
        for vec in vecs.tolist():
            vec_list = [float(v) for v in vec]
            if len(vec_list) != self.dimension:
                raise ValueError(
                    f"Generated embedding dimension {len(vec_list)} does not match expected {self.dimension}."
                )
            result.append(vec_list)
        return result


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
        if provider_key in {"placeholder", "stub"}:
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
        dimension: int = 384,
        **kwargs: Any,
    ) -> BaseEmbeddingProvider:
        """Instantiate an embedding provider based on provider name."""
        provider_key = provider_name.lower().strip()
        if provider_key in {"placeholder", "stub"}:
            return PlaceholderEmbeddingProvider(
                model_name=model_name or "placeholder-embedder",
                dimension=dimension,
            )
        if provider_key in {"mock", "deterministic", "test"}:
            return DeterministicMockEmbeddingProvider(
                model_name=model_name or "mock-embedder",
                dimension=dimension,
            )
        if provider_key in {"local", "sentence-transformers", "huggingface"}:
            return LocalSentenceTransformerEmbeddingProvider(
                model_name=model_name or "all-MiniLM-L6-v2",
                dimension=dimension,
                **kwargs,
            )

        raise LLMProviderError(
            f"Embedding provider '{provider_name}' is not recognized. "
            "Supported providers: 'local', 'sentence-transformers', 'mock', 'placeholder'."
        )
