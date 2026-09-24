"""Knowledge store interface and storage abstraction.

Abstracts physical storage layers (vector databases, relational metadata tables,
and flat-file document stores) from domain logic.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from app.models.knowledge import KnowledgeChunk, KnowledgeSource


class BaseKnowledgeStore(ABC):
    """Abstract interface for storing and querying evolutionary knowledge assets."""

    @abstractmethod
    def add_source(self, source: KnowledgeSource) -> str:
        """Register a validated knowledge source into the catalog.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError

    @abstractmethod
    def add_chunks(self, chunks: list[KnowledgeChunk]) -> list[str]:
        """Index a batch of knowledge chunks with embedding vectors and metadata.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Perform vector similarity search over indexed chunks.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class KnowledgeStore(BaseKnowledgeStore):
    """Concrete storage orchestrator managing vector indices and relational metadata.

    Future implementation will connect to pgvector / SQLite / external vector stores.

    Implementation intentionally deferred.
    """

    def __init__(self, connection_uri: Optional[str] = None) -> None:
        self.connection_uri = connection_uri

    def add_source(self, source: KnowledgeSource) -> str:
        # TODO: Implement source catalog storage in Phase 2
        raise NotImplementedError("Source catalog storage is deferred.")

    def add_chunks(self, chunks: list[KnowledgeChunk]) -> list[str]:
        # TODO: Implement chunk ingestion and vector indexing in Phase 2
        raise NotImplementedError("Chunk vector indexing is deferred.")

    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        # TODO: Implement vector similarity search in Phase 2
        raise NotImplementedError("Vector search is deferred.")
