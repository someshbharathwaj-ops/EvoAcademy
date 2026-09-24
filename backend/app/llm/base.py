"""Abstract interfaces for model-agnostic LLM and embedding providers.

Ensures the mentor architecture is not hard-coded to any single vendor
(e.g., OpenAI, Anthropic, Google, Ollama, HuggingFace, or vLLM).
"""

from abc import ABC, abstractmethod
from typing import Any, Optional
from pydantic import BaseModel, Field


class LLMMessage(BaseModel):
    """Encapsulates a message turn in a multi-turn conversation.

    Attributes:
        role: Role identifier ('system', 'user', 'assistant').
        content: Textual content of the message turn.
    """

    role: str
    content: str


class LLMResponse(BaseModel):
    """Encapsulates the raw completion output from a language model provider.

    Attributes:
        content: Generated text string.
        model_name: Identifier of the executing model.
        prompt_tokens: Number of prompt/input tokens consumed.
        completion_tokens: Number of output tokens generated.
        raw_response: Provider-specific response payload for inspection.
    """

    content: str
    model_name: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    raw_response: dict[str, Any] = Field(default_factory=dict)


class BaseLLMProvider(ABC):
    """Abstract contract for text completion and conversational language models."""

    @abstractmethod
    def generate(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> LLMResponse:
        """Submit messages to the model and return a standardized response.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class BaseEmbeddingProvider(ABC):
    """Abstract contract for vector embedding models."""

    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        """Generate a dense vector representation for a single text string.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate dense vector representations for a batch of text strings.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError
