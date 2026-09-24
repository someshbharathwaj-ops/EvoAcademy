"""Knowledge retrieval interface and placeholder implementation.

Retrieves verified evidence from textbooks, peer-reviewed literature,
and benchmark archives to ground mentor responses.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.models.knowledge import KnowledgeChunk
from app.models.query import Query


class BaseRetriever(ABC):
    """Abstract interface for knowledge retrieval components."""

    @abstractmethod
    def retrieve(
        self,
        query: str | Query,
        top_k: int = 5,
        filters: Optional[dict] = None,
    ) -> list[KnowledgeChunk]:
        """Retrieve relevant knowledge chunks matching the query.

        Args:
            query: User inquiry or Query model.
            top_k: Number of most relevant chunks to return.
            filters: Optional metadata filters (e.g., topic, source_type).

        Returns:
            List of grounded KnowledgeChunk instances.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class KnowledgeRetriever(BaseRetriever):
    """Retrieves grounded evidence from indexed evolutionary computation knowledge.

    Future implementation will support hybrid search (dense embeddings + sparse BM25),
    cross-encoder re-ranking, and source credibility weighting.

    Implementation intentionally deferred.
    """

    def __init__(self, top_k: int = 5, min_score: float = 0.65) -> None:
        self.top_k = top_k
        self.min_score = min_score

    def retrieve(
        self,
        query: str | Query,
        top_k: int = 5,
        filters: Optional[dict] = None,
    ) -> list[KnowledgeChunk]:
        """Executes retrieval against the underlying index.

        TODO: Implement hybrid retrieval and re-ranking in Phase 2.

        Raises:
            NotImplementedError: Retrieval logic is intentionally deferred.
        """
        raise NotImplementedError("KnowledgeRetriever logic is intentionally deferred.")
