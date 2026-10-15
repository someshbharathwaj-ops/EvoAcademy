"""Knowledge retrieval interface and concrete hybrid/vector/sparse implementations.

Retrieves verified evidence from indexed evolutionary computation knowledge
assets to ground mentor responses. Supports configurable retrieval modes:
    - 'dense': Dense vector similarity search via ChromaDB
    - 'bm25': Sparse lexical search with domain-aware tokenization
    - 'hybrid': Reciprocal Rank Fusion (RRF) combining dense and BM25 results
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Optional

from app.core.config import settings
from app.knowledge.knowledge_store import BaseKnowledgeStore, KnowledgeStore
from app.llm.base import BaseEmbeddingProvider
from app.llm.provider import LLMProviderFactory
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query


class BaseRetriever(ABC):
    """Abstract interface for knowledge retrieval components."""

    @abstractmethod
    def retrieve(
        self,
        query: str | Query,
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Retrieve relevant knowledge chunks matching the query.

        Args:
            query: User inquiry string or Query model.
            top_k: Number of most relevant chunks to return.
            filters: Optional metadata filters (e.g., topic, source_id).

        Returns:
            List of grounded KnowledgeChunk instances.
        """
        raise NotImplementedError


class KnowledgeRetriever(BaseRetriever):
    """Unified knowledge retrieval orchestrator supporting dense, BM25, and hybrid modes.

    Key characteristics:
    - Lazy provider & store initialization: No import-time side effects.
    - Configurable retrieval mode ('dense', 'bm25', 'hybrid').
    - Reciprocal Rank Fusion (RRF) combining dense semantics with exact technical BM25 terms.
    - Zero hallucination: Returns an empty list when evidence is absent.
    - Self-healing index: Automatically synchronizes BM25 index from store if empty.
    """

    def __init__(
        self,
        knowledge_store: Optional[BaseKnowledgeStore] = None,
        embedding_provider: Optional[BaseEmbeddingProvider] = None,
        bm25_retriever: Optional[BaseRetriever] = None,
        bm25_persist_path: Optional[str] = None,
        retrieval_mode: Optional[str] = None,
        top_k: int = 5,
        min_score: float = 0.0,
        dense_candidate_k: Optional[int] = None,
        bm25_candidate_k: Optional[int] = None,
        rrf_k: Optional[int] = None,
        dense_weight: Optional[float] = None,
        bm25_weight: Optional[float] = None,
    ) -> None:
        self._knowledge_store = knowledge_store
        self._embedding_provider = embedding_provider
        self._bm25_retriever = bm25_retriever
        self._bm25_persist_path = bm25_persist_path

        # Mode configuration
        raw_mode = retrieval_mode or getattr(settings.knowledge, "retrieval_mode", "hybrid")
        self.retrieval_mode = raw_mode.lower()
        if self.retrieval_mode not in ("dense", "bm25", "hybrid"):
            raise ValueError(
                f"Invalid retrieval_mode '{self.retrieval_mode}'. Must be 'dense', 'bm25', or 'hybrid'."
            )

        self.top_k = top_k
        self.min_score = min_score
        self.dense_candidate_k = (
            dense_candidate_k
            if dense_candidate_k is not None
            else getattr(settings.knowledge, "dense_candidate_k", 10)
        )
        self.bm25_candidate_k = (
            bm25_candidate_k
            if bm25_candidate_k is not None
            else getattr(settings.knowledge, "bm25_candidate_k", 10)
        )
        self.rrf_k = rrf_k if rrf_k is not None else getattr(settings.knowledge, "rrf_k", 60)
        self.dense_weight = (
            dense_weight
            if dense_weight is not None
            else getattr(settings.knowledge, "dense_weight", 1.0)
        )
        self.bm25_weight = (
            bm25_weight
            if bm25_weight is not None
            else getattr(settings.knowledge, "bm25_weight", 1.0)
        )

    @property
    def knowledge_store(self) -> BaseKnowledgeStore:
        """Lazily initialize knowledge store if not explicitly injected."""
        if self._knowledge_store is None:
            self._knowledge_store = KnowledgeStore(
                persist_dir=settings.knowledge.persist_dir,
                collection_name=settings.knowledge.collection_name,
            )
        return self._knowledge_store

    @property
    def embedding_provider(self) -> BaseEmbeddingProvider:
        """Lazily initialize embedding provider if not explicitly injected."""
        if self._embedding_provider is None:
            self._embedding_provider = LLMProviderFactory.create_embedding_provider(
                provider_name=settings.knowledge.embedding_provider,
                model_name=settings.knowledge.embedding_model,
                dimension=settings.knowledge.embedding_dimension,
            )
        return self._embedding_provider

    @property
    def bm25_retriever(self) -> BaseRetriever:
        """Lazily initialize BM25Retriever with automatic store bootstrapping."""
        if self._bm25_retriever is None:
            from app.knowledge.bm25 import BM25Index, BM25Retriever

            if self._bm25_persist_path:
                retriever = BM25Retriever(persist_path=self._bm25_persist_path)
                if retriever.index.doc_count == 0 and hasattr(self.knowledge_store, "get_all_chunks"):
                    chunks = self.knowledge_store.get_all_chunks()
                    if chunks:
                        retriever.index.add_chunks(chunks)
                        try:
                            retriever.index.save(self._bm25_persist_path)
                        except Exception:
                            pass
            elif self._knowledge_store is not None:
                # Custom injected knowledge store: build dedicated in-memory index from this store
                idx = BM25Index()
                if hasattr(self._knowledge_store, "get_all_chunks"):
                    chunks = self._knowledge_store.get_all_chunks()
                    if chunks:
                        idx.add_chunks(chunks)
                retriever = BM25Retriever(index=idx)
            else:
                persist_path = getattr(settings.knowledge, "bm25_persist_path", "data/bm25/bm25_index.json")
                retriever = BM25Retriever(persist_path=persist_path)

                # If index is empty but store has documents, synchronize from store
                if retriever.index.doc_count == 0 and hasattr(self.knowledge_store, "get_all_chunks"):
                    chunks = self.knowledge_store.get_all_chunks()
                    if chunks:
                        retriever.index.add_chunks(chunks)
                        if persist_path:
                            try:
                                retriever.index.save(persist_path)
                            except Exception:
                                pass

            self._bm25_retriever = retriever
        return self._bm25_retriever

    def _retrieve_dense(
        self,
        query_text: str,
        limit: int,
        filters: Optional[dict[str, Any]] = None,
    ) -> tuple[list[KnowledgeChunk], list[float]]:
        """Executes dense vector search and returns chunks along with query vector."""
        query_vector = self.embedding_provider.embed_text(query_text)
        chunks = self.knowledge_store.search(
            query_vector=query_vector,
            top_k=limit,
            filters=filters,
        )
        for rank_1b, chunk in enumerate(chunks, start=1):
            chunk.metadata["dense_rank"] = rank_1b
            chunk.metadata["dense_score"] = chunk.metadata.get("similarity_score", 0.0)
            chunk.metadata["retrieval_mode"] = "dense"
        return chunks, query_vector

    def _retrieve_bm25(
        self,
        query_text: str,
        limit: int,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Executes sparse BM25 search."""
        chunks = self.bm25_retriever.retrieve(
            query=query_text,
            top_k=limit,
            filters=filters,
        )
        for chunk in chunks:
            bm25_s = chunk.metadata.get("bm25_score", 1.0)
            norm_s = min(0.95, max(0.50, 0.50 + 0.04 * min(bm25_s, 10.0)))
            chunk.metadata["similarity_score"] = round(norm_s, 4)
        return chunks

    def retrieve(
        self,
        query: str | Query,
        top_k: Optional[int] = None,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Executes retrieval according to configured mode (dense, bm25, or hybrid).

        Args:
            query: Query string or Query model.
            top_k: Maximum chunks to return (overrides default self.top_k if given).
            filters: Metadata filter criteria (e.g. {'source_id': 'ga_fundamentals'}).

        Returns:
            Ranked list of KnowledgeChunk instances meeting minimum relevance threshold.
        """
        query_text = query.text if isinstance(query, Query) else str(query)
        query_text = query_text.strip()
        if not query_text:
            return []

        limit = top_k if top_k is not None else self.top_k
        if limit <= 0:
            return []

        if self.retrieval_mode == "dense":
            chunks, _ = self._retrieve_dense(query_text, limit, filters)
            if self.min_score > 0.0:
                chunks = [
                    c for c in chunks
                    if c.metadata.get("similarity_score", 1.0) >= self.min_score
                ]
            return chunks

        elif self.retrieval_mode == "bm25":
            chunks = self._retrieve_bm25(query_text, limit, filters)
            if self.min_score > 0.0:
                chunks = [
                    c for c in chunks
                    if c.metadata.get("similarity_score", 1.0) >= self.min_score
                ]
            return chunks

        else:  # 'hybrid'
            from app.knowledge.fusion import reciprocal_rank_fusion

            dense_k = max(self.dense_candidate_k, limit * 2)
            bm25_k = max(self.bm25_candidate_k, limit * 2)

            dense_chunks, query_vector = self._retrieve_dense(query_text, dense_k, filters)
            bm25_chunks = self._retrieve_bm25(query_text, bm25_k, filters)

            fused_chunks = reciprocal_rank_fusion(
                ranked_lists=[dense_chunks, bm25_chunks],
                weights=[self.dense_weight, self.bm25_weight],
                list_names=["dense", "bm25"],
                rrf_k=self.rrf_k,
                top_k=limit,
            )

            # Ensure similarity_score reflects true vector similarity if embedding exists,
            # or dense_score from vector search, or normalized pseudo-similarity in [0.50, 0.95] for BM25-only matches
            for chunk in fused_chunks:
                if chunk.embedding is not None and query_vector:
                    dot = sum(a * b for a, b in zip(query_vector, chunk.embedding))
                    chunk.metadata["similarity_score"] = round(max(0.0, min(1.0, dot)), 4)
                elif chunk.metadata.get("dense_score") is not None:
                    chunk.metadata["similarity_score"] = round(float(chunk.metadata["dense_score"]), 4)
                elif "similarity_score" not in chunk.metadata or chunk.metadata.get("similarity_score", 0.0) > 1.0:
                    bm25_s = chunk.metadata.get("bm25_score", 1.0)
                    norm_s = min(0.95, max(0.50, 0.50 + 0.04 * min(bm25_s, 10.0)))
                    chunk.metadata["similarity_score"] = round(norm_s, 4)

            if self.min_score > 0.0:
                fused_chunks = [
                    c for c in fused_chunks
                    if c.metadata.get("similarity_score", 1.0) >= self.min_score
                ]

            return fused_chunks
