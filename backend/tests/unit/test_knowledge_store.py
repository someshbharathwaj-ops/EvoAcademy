"""Unit tests for persistent ChromaDB KnowledgeStore operations."""

import pytest
from app.knowledge.knowledge_store import KnowledgeStore
from app.llm.provider import DeterministicMockEmbeddingProvider
from app.models.knowledge import KnowledgeChunk, KnowledgeSource, SourceType


@pytest.fixture
def store(tmp_path):
    """Fixture providing an isolated KnowledgeStore backed by a temp directory."""
    persist_dir = tmp_path / "test_chroma"
    return KnowledgeStore(
        persist_dir=str(persist_dir),
        collection_name="test_evolutionary_knowledge",
    )


@pytest.fixture
def mock_embedder():
    return DeterministicMockEmbeddingProvider(dimension=64)


def test_knowledge_store_empty_collection(store, mock_embedder) -> None:
    """Ensure search and operations on empty store handle gracefully without error."""
    assert store.count() == 0
    assert store.list_sources() == []
    assert store.get_chunk("nonexistent") is None

    # Search against empty store returns empty list
    query_vec = mock_embedder.embed_text("Empty query test")
    results = store.search(query_vec, top_k=5)
    assert results == []


def test_knowledge_store_add_and_get_chunk(store, mock_embedder) -> None:
    """Ensure chunks can be indexed with embeddings and retrieved by ID."""
    content = "Genetic algorithms balance exploration and exploitation."
    vec = mock_embedder.embed_text(content)

    chunk = KnowledgeChunk(
        chunk_id="ga_0001",
        source_id="ga_intro",
        source_title="Introduction to GAs",
        section_path="Fundamentals > Overview",
        content=content,
        chunk_index=0,
        content_hash="hash_12345",
        metadata={"tags": ["ga", "overview"], "author": "Tester"},
        embedding=vec,
    )

    indexed_ids = store.add_chunks([chunk])
    assert indexed_ids == ["ga_0001"]
    assert store.count() == 1

    retrieved = store.get_chunk("ga_0001")
    assert retrieved is not None
    assert retrieved.chunk_id == "ga_0001"
    assert retrieved.source_id == "ga_intro"
    assert retrieved.source_title == "Introduction to GAs"
    assert retrieved.content == content
    assert retrieved.content_hash == "hash_12345"
    assert retrieved.metadata.get("tags") == ["ga", "overview"]


def test_knowledge_store_idempotent_reingest(store, mock_embedder) -> None:
    """Ensure re-adding the same chunk does not create duplicates."""
    content = "Differential Evolution uses vector differences."
    vec = mock_embedder.embed_text(content)

    chunk = KnowledgeChunk(
        chunk_id="de_0001",
        source_id="de_intro",
        source_title="DE Overview",
        content=content,
        content_hash="de_hash_1",
        embedding=vec,
    )

    # First indexing
    store.add_chunks([chunk])
    assert store.count() == 1

    # Second indexing of same chunk (upsert)
    store.add_chunks([chunk])
    assert store.count() == 1


def test_knowledge_store_delete_and_source_queries(store, mock_embedder) -> None:
    """Verify retrieval by source_id, deletion by ID, and deletion by source."""
    c1 = KnowledgeChunk(
        chunk_id="src1_0000",
        source_id="src1",
        source_title="Source One",
        content="First paragraph of source one.",
        chunk_index=0,
        content_hash="h1",
        embedding=mock_embedder.embed_text("First paragraph"),
    )
    c2 = KnowledgeChunk(
        chunk_id="src1_0001",
        source_id="src1",
        source_title="Source One",
        content="Second paragraph of source one.",
        chunk_index=1,
        content_hash="h2",
        embedding=mock_embedder.embed_text("Second paragraph"),
    )
    c3 = KnowledgeChunk(
        chunk_id="src2_0000",
        source_id="src2",
        source_title="Source Two",
        content="First paragraph of source two.",
        chunk_index=0,
        content_hash="h3",
        embedding=mock_embedder.embed_text("Source two content"),
    )

    store.add_chunks([c1, c2, c3])
    assert store.count() == 3

    # Query by source
    src1_chunks = store.get_chunks_by_source("src1")
    assert len(src1_chunks) == 2
    assert [c.chunk_id for c in src1_chunks] == ["src1_0000", "src1_0001"]

    sources = store.list_sources()
    assert sorted(sources) == ["src1", "src2"]

    # Delete single chunk
    deleted = store.delete_chunks(["src1_0000"])
    assert deleted == 1
    assert store.count() == 2

    # Delete by source
    del_count = store.delete_by_source("src2")
    assert del_count == 1
    assert store.count() == 1
    assert store.list_sources() == ["src1"]


def test_knowledge_store_vector_similarity_search(store, mock_embedder) -> None:
    """Verify vector search returns ranked chunks with similarity scores."""
    content_target = "Covariance Matrix Adaptation Evolution Strategy (CMA-ES)"
    content_distractor = "Traveling Salesperson Problem with Order Crossover"

    c_target = KnowledgeChunk(
        chunk_id="cma_01",
        source_id="cma_es",
        content=content_target,
        embedding=mock_embedder.embed_text(content_target),
    )
    c_dist = KnowledgeChunk(
        chunk_id="tsp_01",
        source_id="tsp",
        content=content_distractor,
        embedding=mock_embedder.embed_text(content_distractor),
    )

    store.add_chunks([c_target, c_dist])

    # Query matches target exactly
    query_vec = mock_embedder.embed_text(content_target)
    results = store.search(query_vec, top_k=2)

    assert len(results) == 2
    top_result = results[0]
    assert top_result.chunk_id == "cma_01"
    assert top_result.metadata.get("similarity_score") is not None
    # Cosine distance to self is ~0, similarity is ~1.0
    assert top_result.metadata.get("similarity_score") > 0.99
