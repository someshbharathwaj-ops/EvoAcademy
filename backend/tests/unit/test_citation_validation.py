"""Unit tests for citation validation and provenance enforcement.

Validates that CitationManager formats retrieved chunks into CitationResponse payloads,
retains complete provenance metadata, and that unknown or fabricated chunk IDs are rejected.
"""

import pytest

from app.api.schemas import CitationResponse
from app.knowledge.citation_manager import CitationManager
from app.knowledge.source_manager import SourceManager
from app.models.knowledge import KnowledgeChunk, KnowledgeSource, SourceType


@pytest.fixture
def source_manager(tmp_path) -> SourceManager:
    """Fixture providing a configured SourceManager with a test source."""
    registry_file = tmp_path / "sources.json"
    mgr = SourceManager(metadata_path=str(registry_file))
    source = KnowledgeSource(
        source_id="src-test-01",
        title="Introduction to Genetic Algorithms",
        authors=["David Goldberg"],
        publication_year=1989,
        source_type=SourceType.TEXTBOOK,
        tags=["ga", "fundamentals"],
    )
    mgr.register_source(source)
    return mgr


@pytest.fixture
def citation_manager() -> CitationManager:
    """Fixture providing a CitationManager instance."""
    return CitationManager()


def test_build_citation_responses_preserves_provenance(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verify that build_citation_responses maps KnowledgeChunk metadata to CitationResponse."""
    chunk = KnowledgeChunk(
        chunk_id="chk-ga-001",
        source_id="src-test-01",
        content="Selection pressure biases reproductive opportunities toward higher fitness.",
        section_path=["Fundamentals", "Selection"],
        metadata={"score": 0.88},
    )

    citations = citation_manager.build_citation_responses([chunk], source_manager)
    assert len(citations) == 1

    cit = citations[0]
    assert isinstance(cit, CitationResponse)
    assert cit.source_id == "src-test-01"
    assert cit.title == "Introduction to Genetic Algorithms"
    assert cit.authors == ["David Goldberg"]
    assert cit.year == 1989
    assert cit.chunk_id == "chk-ga-001"
    assert cit.section == "Fundamentals > Selection"
    assert "Selection pressure biases" in cit.relevant_text
    assert cit.relevance_score == 0.88


def test_validate_citations_rejects_unknown_chunk_id(
    citation_manager: CitationManager,
) -> None:
    """Ensure validate_citations rejects citation referencing a chunk ID not in evidence."""
    evidence_chunk = KnowledgeChunk(
        chunk_id="valid-chk-001",
        source_id="src-test-01",
        content="Valid evidence content.",
    )
    fabricated_citation = CitationResponse(
        source_id="src-test-01",
        chunk_id="fabricated-chk-999",
        title="Fabricated Title",
    )
    valid_citation = CitationResponse(
        source_id="src-test-01",
        chunk_id="valid-chk-001",
        title="Valid Title",
    )

    validated = citation_manager.validate_citations(
        citations=[fabricated_citation, valid_citation],
        evidence_chunks=[evidence_chunk],
    )

    assert len(validated) == 1
    assert validated[0].chunk_id == "valid-chk-001"


def test_validate_citations_empty_evidence(citation_manager: CitationManager) -> None:
    """Ensure validate_citations returns empty list when no evidence chunks exist."""
    citation = CitationResponse(
        source_id="src-test-01",
        chunk_id="any-chk",
    )
    validated = citation_manager.validate_citations(
        citations=[citation],
        evidence_chunks=[],
    )
    assert validated == []
