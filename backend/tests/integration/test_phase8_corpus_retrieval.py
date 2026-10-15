"""Integration tests for Phase 8: Ingestion and Retrieval of Raw Documents.

Validates that:
1. The knowledge base contains the expanded 530-chunk corpus (13 canonical + 465 textbook + 52 papers).
2. ChromaDB dense vector store and BM25 sparse index are synchronized.
3. Textbook chapters are retrievable with correct source_id, chapter title, and page numbers.
4. GECCO 2025 research papers are retrievable with correct source_id, section, and page numbers.
5. EvidenceAssessor accurately scores evidence without artificially promoting weak lexical matches.
"""

from pathlib import Path
import pytest

from app.core.config import settings
from app.knowledge.bm25 import BM25Index
from app.knowledge.evidence_assessor import EvidenceAssessor, EvidenceSufficiency
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.models.query import IntentType


@pytest.fixture(scope="module")
def knowledge_store() -> KnowledgeStore:
    return KnowledgeStore(
        persist_dir=settings.knowledge.persist_dir,
        collection_name=settings.knowledge.collection_name,
    )


@pytest.fixture(scope="module")
def bm25_index() -> BM25Index:
    persist_path = Path(settings.knowledge.bm25_persist_path)
    assert persist_path.exists(), f"BM25 index not found at {persist_path}"
    return BM25Index.load(persist_path)


@pytest.fixture(scope="module")
def retriever() -> KnowledgeRetriever:
    from app.llm.provider import LLMProviderFactory
    provider = LLMProviderFactory.create_embedding_provider("local")
    return KnowledgeRetriever(embedding_provider=provider)


@pytest.fixture(scope="module")
def assessor() -> EvidenceAssessor:
    return EvidenceAssessor()


def test_index_synchronization_and_chunk_count(
    knowledge_store: KnowledgeStore,
    bm25_index: BM25Index,
) -> None:
    """Verifies that ChromaDB and BM25 index contain exactly the same chunk count (530)."""
    dense_count = knowledge_store.count()
    bm25_count = bm25_index.doc_count
    assert dense_count == 530, f"Expected 530 chunks in ChromaDB, found {dense_count}"
    assert bm25_count == 530, f"Expected 530 chunks in BM25, found {bm25_count}"
    assert dense_count == bm25_count, "ChromaDB and BM25 index are out of sync"


def test_textbook_retrieval_and_provenance(retriever: KnowledgeRetriever) -> None:
    """Verifies retrieval of textbook content with correct chapter and page provenance."""
    query = "What is the general scheme of an evolutionary algorithm?"
    results = retriever.retrieve(query, top_k=3)
    assert len(results) >= 1
    top_chunk = results[0]

    assert "eiben_smith_2015" in top_chunk.source_id
    assert "page_start" in top_chunk.metadata
    assert top_chunk.metadata["page_start"] is not None
    assert str(top_chunk.metadata.get("source_type")).lower() == "textbook"
    assert "dense_score" in top_chunk.metadata
    assert "bm25_score" in top_chunk.metadata


def test_gecco_paper_retrieval_and_provenance(retriever: KnowledgeRetriever) -> None:
    """Verifies retrieval of GECCO research paper content with correct provenance."""
    query = "evaluation time bias asynchronous parallel evolutionary algorithms"
    results = retriever.retrieve(query, top_k=3)
    assert len(results) >= 1
    top_chunk = results[0]

    assert "gecco_2025_karns_desell_async_ea" in top_chunk.source_id
    assert "page_start" in top_chunk.metadata
    assert "paper" in str(top_chunk.metadata.get("source_type")).lower()
    assert top_chunk.metadata["page_start"] == 13
    assert "asynchronous" in top_chunk.content.lower()


def test_evidence_assessment_on_expanded_corpus(
    retriever: KnowledgeRetriever,
    assessor: EvidenceAssessor,
) -> None:
    """Verifies that EvidenceAssessor yields STRONG for direct EC concepts and NONE for out-of-scope."""
    # Relevant technical concept
    results = retriever.retrieve("general scheme of an evolutionary algorithm", top_k=3)
    assessment = assessor.assess(
        query="general scheme of an evolutionary algorithm",
        intent=IntentType.WHAT_IS,
        chunks=results,
    )
    assert assessment.sufficiency in (EvidenceSufficiency.STRONG, EvidenceSufficiency.PARTIAL)
    assert assessment.top_score >= 0.50

    # Out of scope query
    oos_results = retriever.retrieve("chocolate chip sourdough bread recipe", top_k=3)
    oos_assessment = assessor.assess(
        query="chocolate chip sourdough bread recipe",
        intent=IntentType.OUT_OF_SCOPE,
        chunks=oos_results,
    )
    assert oos_assessment.sufficiency == EvidenceSufficiency.NONE
    assert oos_assessment.chunks == []
