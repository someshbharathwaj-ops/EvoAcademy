"""Integration tests for the complete Knowledge Ingestion and Retrieval pipeline."""

from pathlib import Path
import pytest

from app.knowledge.chunker import MarkdownChunker
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.llm.provider import DeterministicMockEmbeddingProvider


REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
KB_DIR = REPO_ROOT / "knowledge_base"


def test_initial_corpus_exists() -> None:
    """Verify that all initial corpus Markdown documents exist under knowledge_base."""
    assert KB_DIR.exists()
    md_files = list(KB_DIR.rglob("*.md"))
    assert len(md_files) >= 4, f"Expected at least 4 markdown files in {KB_DIR}, found {len(md_files)}"

    file_names = {f.name for f in md_files}
    assert "genetic_algorithms.md" in file_names
    assert "evolution_strategies.md" in file_names
    assert "differential_evolution.md" in file_names
    assert "multi_objective_nsga2.md" in file_names
    assert "genetic_operators.md" in file_names


def test_end_to_end_ingestion_and_retrieval(tmp_path) -> None:
    """Test full ingestion of knowledge_base into ChromaDB and retrieval query."""
    persist_dir = tmp_path / "e2e_chroma"
    collection_name = "e2e_evolutionary_knowledge"

    chunker = MarkdownChunker(target_chunk_size=400, chunk_overlap=50)
    provider = DeterministicMockEmbeddingProvider(dimension=64)
    store = KnowledgeStore(persist_dir=str(persist_dir), collection_name=collection_name)

    # 1. Ingest all corpus documents
    md_files = sorted(list(KB_DIR.rglob("*.md")))
    total_indexed = 0

    for doc_path in md_files:
        chunks = chunker.chunk_document(doc_path)
        assert len(chunks) > 0
        vectors = provider.embed_batch([c.content for c in chunks])
        for c, v in zip(chunks, vectors):
            c.embedding = v
        indexed_ids = store.add_chunks(chunks, embeddings=vectors)
        total_indexed += len(indexed_ids)

    initial_count = store.count()
    assert initial_count > 0
    assert initial_count == total_indexed

    # 2. Test Idempotence: re-ingest all documents
    for doc_path in md_files:
        chunks = chunker.chunk_document(doc_path)
        vectors = provider.embed_batch([c.content for c in chunks])
        store.add_chunks(chunks, embeddings=vectors)

    reingest_count = store.count()
    assert reingest_count == initial_count, "Re-ingestion must not create duplicate chunks"

    # 3. Test Persistence across restarts (new instance pointing to same directory)
    new_store_instance = KnowledgeStore(
        persist_dir=str(persist_dir),
        collection_name=collection_name,
    )
    assert new_store_instance.count() == initial_count

    # 4. Test Retrieval
    retriever = KnowledgeRetriever(
        knowledge_store=new_store_instance,
        embedding_provider=provider,
        top_k=3,
    )

    # Query for Differential Evolution trial vectors
    query_text = "How does Differential Evolution generate trial vectors?"
    results = retriever.retrieve(query_text, top_k=3)

    assert len(results) > 0
    # The top retrieved chunk should have stable identifiers and source metadata
    top_chunk = results[0]
    assert top_chunk.chunk_id is not None
    assert top_chunk.source_id is not None
    assert top_chunk.source_title is not None
    assert top_chunk.content is not None
    assert "similarity_score" in top_chunk.metadata


def test_changed_document_reindexing(tmp_path) -> None:
    """Verify that editing a document and re-indexing updates chunks without stale duplicates."""
    persist_dir = tmp_path / "changed_doc_chroma"
    collection_name = "change_test"

    doc_file = tmp_path / "dynamic_doc.md"
    doc_file.write_text(
        """---
title: "Dynamic Doc"
source_id: "dyn_doc"
---
# Original Section
Original text content that will be modified.
""",
        encoding="utf-8",
    )

    chunker = MarkdownChunker(target_chunk_size=300)
    provider = DeterministicMockEmbeddingProvider(dimension=64)
    store = KnowledgeStore(persist_dir=str(persist_dir), collection_name=collection_name)

    # First ingestion
    chunks_v1 = chunker.chunk_document(doc_file)
    vecs_v1 = provider.embed_batch([c.content for c in chunks_v1])
    store.add_chunks(chunks_v1, embeddings=vecs_v1)
    assert store.count() == 1
    assert "Original text" in store.get_chunks_by_source("dyn_doc")[0].content

    # Modify document
    doc_file.write_text(
        """---
title: "Dynamic Doc"
source_id: "dyn_doc"
---
# Updated Section
Updated text content completely replacing original.
""",
        encoding="utf-8",
    )

    # Re-index
    chunks_v2 = chunker.chunk_document(doc_file)
    vecs_v2 = provider.embed_batch([c.content for c in chunks_v2])
    # Delete old source chunks to prevent orphans, then insert new
    store.delete_by_source("dyn_doc")
    store.add_chunks(chunks_v2, embeddings=vecs_v2)

    assert store.count() == 1
    updated_chunks = store.get_chunks_by_source("dyn_doc")
    assert len(updated_chunks) == 1
    assert "Updated text content" in updated_chunks[0].content
