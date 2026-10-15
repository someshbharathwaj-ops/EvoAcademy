"""Unit tests for Hybrid KnowledgeRetriever (Phase 7)."""

import pytest
from app.knowledge.bm25 import BM25Index, BM25Retriever
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.llm.provider import DeterministicMockEmbeddingProvider
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query


@pytest.fixture
def hybrid_setup(tmp_path):
    chroma_dir = tmp_path / "chroma_hybrid_test"
    bm25_path = tmp_path / "bm25_hybrid_index.json"

    store = KnowledgeStore(
        persist_dir=str(chroma_dir),
        collection_name="hybrid_test_col",
    )
    provider = DeterministicMockEmbeddingProvider(dimension=64)

    # 3 distinct chunks
    chunks = [
        KnowledgeChunk(
            chunk_id="chunk_nsga2",
            source_id="nsga2_doc",
            source_title="NSGA-II Guide",
            section_path=["Multi-Objective", "NSGA-II"],
            content="NSGA-II utilizes non-dominated sorting and crowding distance metric to preserve front diversity.",
            embedding=provider.embed_text("NSGA-II non-dominated sorting and crowding distance"),
        ),
        KnowledgeChunk(
            chunk_id="chunk_cmaes",
            source_id="cmaes_doc",
            source_title="CMA-ES Primer",
            section_path=["Continuous", "CMA-ES"],
            content="CMA-ES adapts the full covariance matrix of a multivariate normal mutation distribution.",
            embedding=provider.embed_text("CMA-ES covariance matrix multivariate normal mutation"),
        ),
        KnowledgeChunk(
            chunk_id="chunk_de",
            source_id="de_doc",
            source_title="Differential Evolution",
            section_path=["Operators", "DE"],
            content="Differential Evolution uses vector differences for mutation and binomial crossover.",
            embedding=provider.embed_text("Differential Evolution vector differences binomial crossover"),
        ),
    ]
    store.add_chunks(chunks)

    # Build and save BM25 index
    bm25_index = BM25Index()
    bm25_index.add_chunks(chunks)
    bm25_index.save(bm25_path)
    bm25_retriever = BM25Retriever(index=bm25_index, persist_path=bm25_path)

    return {
        "store": store,
        "provider": provider,
        "bm25_path": bm25_path,
        "bm25_retriever": bm25_retriever,
        "chunks": chunks,
    }


def test_retrieval_mode_dense(hybrid_setup) -> None:
    """Verify retriever in mode='dense' performs pure dense vector search."""
    retriever = KnowledgeRetriever(
        knowledge_store=hybrid_setup["store"],
        embedding_provider=hybrid_setup["provider"],
        bm25_retriever=hybrid_setup["bm25_retriever"],
        retrieval_mode="dense",
        top_k=2,
    )
    results = retriever.retrieve("covariance matrix adaptation")
    assert len(results) <= 2
    assert all("similarity_score" in c.metadata for c in results)
    assert any(c.chunk_id == "chunk_cmaes" for c in results)


def test_retrieval_mode_bm25(hybrid_setup) -> None:
    """Verify retriever in mode='bm25' performs pure sparse BM25 search."""
    retriever = KnowledgeRetriever(
        knowledge_store=hybrid_setup["store"],
        embedding_provider=hybrid_setup["provider"],
        bm25_retriever=hybrid_setup["bm25_retriever"],
        retrieval_mode="bm25",
        top_k=2,
    )
    results = retriever.retrieve("NSGA-II")
    assert len(results) > 0
    assert results[0].chunk_id == "chunk_nsga2"
    assert "bm25_score" in results[0].metadata
    # Must preserve similarity_score for EvidenceAssessor compatibility
    assert "similarity_score" in results[0].metadata


def test_retrieval_mode_hybrid(hybrid_setup) -> None:
    """Verify retriever in mode='hybrid' combines dense and BM25 using RRF."""
    retriever = KnowledgeRetriever(
        knowledge_store=hybrid_setup["store"],
        embedding_provider=hybrid_setup["provider"],
        bm25_retriever=hybrid_setup["bm25_retriever"],
        retrieval_mode="hybrid",
        dense_candidate_k=5,
        bm25_candidate_k=5,
        top_k=2,
        rrf_k=60,
    )
    results = retriever.retrieve("NSGA-II crowding distance")
    assert len(results) > 0
    assert results[0].chunk_id == "chunk_nsga2"
    assert "rrf_score" in results[0].metadata
    assert results[0].metadata["retrieval_mode"] == "hybrid"
    assert "similarity_score" in results[0].metadata


def test_invalid_retrieval_mode(hybrid_setup) -> None:
    """Verify ValueError is raised if unknown mode is provided."""
    with pytest.raises(ValueError, match="Invalid retrieval_mode 'quantum'"):
        KnowledgeRetriever(
            knowledge_store=hybrid_setup["store"],
            embedding_provider=hybrid_setup["provider"],
            retrieval_mode="quantum",
        )


def test_hybrid_mode_with_query_object(hybrid_setup) -> None:
    """Verify retriever accepts Query object input in hybrid mode."""
    retriever = KnowledgeRetriever(
        knowledge_store=hybrid_setup["store"],
        embedding_provider=hybrid_setup["provider"],
        bm25_retriever=hybrid_setup["bm25_retriever"],
        retrieval_mode="hybrid",
        top_k=2,
    )
    query_obj = Query(query_id="q_test_hybrid", text="Differential Evolution vector difference")
    results = retriever.retrieve(query_obj)
    assert len(results) > 0
    assert results[0].chunk_id == "chunk_de"


def test_auto_sync_bm25_index_from_store(tmp_path) -> None:
    """Verify BM25 index is automatically built from store if index file doesn't exist."""
    chroma_dir = tmp_path / "chroma_auto_sync"
    bm25_path = tmp_path / "non_existent_bm25.json"

    store = KnowledgeStore(
        persist_dir=str(chroma_dir),
        collection_name="sync_col",
    )
    provider = DeterministicMockEmbeddingProvider(dimension=64)

    store.add_chunks([
        KnowledgeChunk(
            chunk_id="sync_c1",
            source_id="s1",
            content="Rechenberg proposed the (1+1)-ES with mutation step size adaptation.",
            embedding=provider.embed_text("Rechenberg 1+1-ES"),
        )
    ])

    # No pre-built BM25 index; retriever should build it on-the-fly
    retriever = KnowledgeRetriever(
        knowledge_store=store,
        embedding_provider=provider,
        bm25_persist_path=str(bm25_path),
        retrieval_mode="bm25",
        top_k=1,
    )
    results = retriever.retrieve("(1+1)-ES")
    assert len(results) == 1
    assert results[0].chunk_id == "sync_c1"
    assert bm25_path.exists()
