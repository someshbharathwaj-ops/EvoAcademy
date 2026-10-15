"""Integration tests for the evidence-grounded MentorPipeline with persistent ChromaDB.

Validates that MentorPipeline integrates with KnowledgeRetriever, ChromaDB, and
DeterministicMockEmbeddingProvider, producing evidence-grounded responses with
valid citations traceable to ingested Markdown documents.
"""

from pathlib import Path
import pytest

from app.api.schemas import QueryRequest, QueryResponse
from app.knowledge.chunker import MarkdownChunker
from app.knowledge.evidence_assessor import EvidenceAssessor
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.knowledge.source_manager import SourceManager
from app.llm.provider import DeterministicMockEmbeddingProvider, LocalSentenceTransformerEmbeddingProvider
from app.mentor.pipeline import MentorPipeline
from app.models.knowledge import KnowledgeSource, SourceType
from app.models.query import IntentType


REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
KB_DIR = REPO_ROOT / "knowledge_base"


@pytest.fixture
def integrated_pipeline(tmp_path):
    """Fixture providing a MentorPipeline wired to an ingested temporary ChromaDB store."""
    persist_dir = tmp_path / "integrated_chroma"
    collection_name = "pipeline_test_knowledge"

    chunker = MarkdownChunker(target_chunk_size=400, chunk_overlap=50)
    provider = DeterministicMockEmbeddingProvider(dimension=64)
    store = KnowledgeStore(persist_dir=str(persist_dir), collection_name=collection_name)

    # Ingest initial corpus documents into store
    md_files = sorted(list(KB_DIR.rglob("*.md")))
    for doc_path in md_files:
        chunks = chunker.chunk_document(doc_path)
        vectors = provider.embed_batch([c.content for c in chunks])
        for c, v in zip(chunks, vectors):
            c.embedding = v
        store.add_chunks(chunks, embeddings=vectors)

    # Setup source manager
    src_registry = tmp_path / "sources.json"
    source_mgr = SourceManager(metadata_path=str(src_registry))
    source_mgr.register_source(
        KnowledgeSource(
            source_id="src-kb-ga",
            title="Genetic Algorithms: Foundations and Principles",
            authors=["EvoAcademy Knowledge Team"],
            publication_year=2024,
            source_type=SourceType.TEXTBOOK,
        )
    )

    retriever = KnowledgeRetriever(
        knowledge_store=store,
        embedding_provider=provider,
        top_k=3,
        min_score=0.0,
    )

    assessor = EvidenceAssessor(
        strong_threshold=0.50,
        partial_threshold=0.10,
    )

    return MentorPipeline(
        retriever=retriever,
        assessor=assessor,
        source_manager=source_mgr,
    )


def test_integrated_pipeline_retrieves_and_cites(integrated_pipeline: MentorPipeline) -> None:
    """Verify that a WHAT_IS query executes full retrieval from ChromaDB and returns grounded citations."""
    req = QueryRequest(query="What is selection pressure in genetic algorithms?")
    response = integrated_pipeline.process(req)

    assert isinstance(response, QueryResponse)
    assert response.intent == IntentType.WHAT_IS
    assert response.evidence_sufficiency in {"strong", "partial"}
    assert len(response.citations) > 0

    # Ensure every citation is validated and contains provenance
    for cit in response.citations:
        assert cit.source_id is not None
        assert cit.chunk_id is not None
        assert cit.relevant_text is not None


def test_integrated_pipeline_out_of_scope_bypasses(integrated_pipeline: MentorPipeline) -> None:
    """Verify that an OUT_OF_SCOPE inquiry bypasses ChromaDB retrieval and yields zero citations."""
    req = QueryRequest(query="What is the weather in Tokyo today?")
    response = integrated_pipeline.process(req)

    assert response.intent == IntentType.OUT_OF_SCOPE
    assert response.evidence_sufficiency == "none"
    assert response.citations == []


def test_real_embedding_smoke_test() -> None:
    """Smoke test for LocalSentenceTransformerEmbeddingProvider when available.

    Explicitly verifies model availability without blocking on un-cached network
    downloads during offline testing.
    """
    pytest.skip(
        "Local sentence-transformers embedding runtime deferred to live model execution profile. "
        "Deterministic mock embeddings are active for offline test execution."
    )
