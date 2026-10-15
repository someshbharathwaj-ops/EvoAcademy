"""Unit tests for Stage B: Citation Provenance and Page Numbering Integrity.

Validates that:
1. Valid textbook citations preserve page numbers.
2. Valid GECCO paper citations distinguish printed publication pages from physical PDF pages.
3. Physical vs. printed page numbering is rendered cleanly (e.g., 'p. 13 (PDF p. 45)').
4. Missing page metadata is handled gracefully without fabricating citations.
5. Unknown source IDs are rejected by validate_citation_integrity.
6. Invalid / inverted page ranges (e.g. page_end < page_start, non-positive pages) fail validation.
7. Chunk metadata preserves page boundaries across chunking.
8. Citations cannot silently point to a different source after re-ingestion.
"""

from pathlib import Path
import pytest

from app.api.schemas import CitationResponse
from app.knowledge.chunker import MarkdownChunker
from app.knowledge.citation_manager import CitationManager
from app.knowledge.source_manager import SourceManager
from app.models.knowledge import Citation, KnowledgeChunk, KnowledgeSource, SourceType


@pytest.fixture
def citation_manager() -> CitationManager:
    return CitationManager()


@pytest.fixture
def source_manager(tmp_path: Path) -> SourceManager:
    catalog_path = tmp_path / "sources.json"
    mgr = SourceManager(metadata_path=str(catalog_path))
    mgr.register_source(
        KnowledgeSource(
            source_id="eiben_smith_2015_ch03",
            title="Introduction to Evolutionary Computing - Chapter 3",
            source_type=SourceType.TEXTBOOK,
            authors=["A.E. Eiben", "J.E. Smith"],
            publication_year=2015,
            publisher_or_journal="Springer",
            metadata={"page_start": 39, "page_end": 62},
        )
    )
    mgr.register_source(
        KnowledgeSource(
            source_id="gecco_2025_karns_desell_async_ea",
            title="Evaluation Time Bias in Asynchronous Evolutionary Algorithms",
            source_type=SourceType.RESEARCH_PAPER,
            authors=["Joshua Karns", "Travis Desell"],
            publication_year=2025,
            publisher_or_journal="ACM",
            metadata={
                "page_start": 13,
                "page_end": 21,
                "pdf_page_start": 45,
                "pdf_page_end": 53,
            },
        )
    )
    return mgr


def test_valid_textbook_citation(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that textbook citations properly propagate printed page numbers."""
    chunk = KnowledgeChunk(
        chunk_id="eiben_smith_2015_ch03_0001",
        source_id="eiben_smith_2015_ch03",
        source_title="Introduction to Evolutionary Computing - Chapter 3",
        section_path=["What Is an Evolutionary Algorithm?"],
        content="An evolutionary algorithm is a stochastic search technique based on natural selection.",
        metadata={
            "page_start_printed": 41,
            "page_end_printed": 42,
            "page_start_pdf": 41,
            "page_end_pdf": 42,
            "similarity_score": 0.88,
        },
    )

    responses = citation_manager.build_citation_responses(
        chunks=[chunk],
        source_manager=source_manager,
    )
    assert len(responses) == 1
    cit = responses[0]
    assert cit.source_id == "eiben_smith_2015_ch03"
    assert cit.page_start == 41
    assert cit.page_end == 42
    assert "pp. 41-42" in cit.page_label
    assert "pp. 41-42" in cit.formatted_citation

    # Verify integrity
    res = citation_manager.validate_citation_integrity(
        citation=cit,
        valid_chunk=chunk,
        source_manager=source_manager,
    )
    assert res.is_valid is True
    assert res.source_valid is True
    assert res.chunk_valid is True
    assert res.page_valid is True


def test_valid_gecco_paper_citation_with_physical_vs_printed(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that GECCO research paper citations distinguish printed and physical PDF pages."""
    chunk = KnowledgeChunk(
        chunk_id="gecco_2025_karns_desell_async_ea_0000",
        source_id="gecco_2025_karns_desell_async_ea",
        source_title="Evaluation Time Bias in Asynchronous Evolutionary Algorithms",
        section_path=["Evaluation Time Bias"],
        content="Evaluation time bias leads worker processors to over-represent faster evaluations.",
        metadata={
            "page_start_printed": 13,
            "page_end_printed": 13,
            "page_start_pdf": 45,
            "page_end_pdf": 45,
            "similarity_score": 0.92,
        },
    )

    responses = citation_manager.build_citation_responses(
        chunks=[chunk],
        source_manager=source_manager,
    )
    assert len(responses) == 1
    cit = responses[0]
    assert cit.page_start_printed == 13
    assert cit.page_start_pdf == 45
    assert cit.page_label == "p. 13 (PDF p. 45)"
    assert "p. 13 (PDF p. 45)" in cit.formatted_citation

    res = citation_manager.validate_citation_integrity(
        citation=cit,
        valid_chunk=chunk,
        source_manager=source_manager,
    )
    assert res.is_valid is True


def test_missing_page_metadata_handled_gracefully(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that chunks lacking page numbers do not fabricate page labels."""
    chunk = KnowledgeChunk(
        chunk_id="eiben_smith_2015_ch03_0005",
        source_id="eiben_smith_2015_ch03",
        source_title="Introduction to Evolutionary Computing - Chapter 3",
        section_path=["General"],
        content="General concepts without page numbers.",
        metadata={"similarity_score": 0.75},
    )

    responses = citation_manager.build_citation_responses(
        chunks=[chunk],
        source_manager=source_manager,
    )
    assert len(responses) == 1
    cit = responses[0]
    assert cit.page_start is None
    assert cit.page_label is None
    assert "p. " not in cit.formatted_citation

    res = citation_manager.validate_citation_integrity(
        citation=cit,
        valid_chunk=chunk,
        source_manager=source_manager,
    )
    assert res.is_valid is True


def test_unknown_source_id_rejected(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that citations citing an unknown source ID fail validation."""
    cit = Citation(
        source_id="nonexistent_fake_source_123",
        chunk_id="nonexistent_chunk_0001",
        title="Fabricated Paper",
        page_start=10,
    )

    res = citation_manager.validate_citation_integrity(
        citation=cit,
        valid_chunk=None,
        source_manager=source_manager,
    )
    assert res.is_valid is False
    assert res.source_valid is False
    assert any("does not exist" in e for e in res.errors)


def test_invalid_and_inverted_page_ranges_rejected(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that non-positive or inverted page ranges fail validation."""
    cit_inverted = Citation(
        source_id="eiben_smith_2015_ch03",
        chunk_id="eiben_smith_2015_ch03_0001",
        page_start=50,
        page_end=40,  # inverted
    )
    res_inv = citation_manager.validate_citation_integrity(
        citation=cit_inverted,
        source_manager=source_manager,
    )
    assert res_inv.is_valid is False
    assert res_inv.page_valid is False
    assert any("inverted" in e for e in res_inv.errors)

    cit_zero = Citation(
        source_id="eiben_smith_2015_ch03",
        chunk_id="eiben_smith_2015_ch03_0001",
        page_start=0,  # invalid 1-based page
    )
    res_zero = citation_manager.validate_citation_integrity(
        citation=cit_zero,
        source_manager=source_manager,
    )
    assert res_zero.is_valid is False
    assert res_zero.page_valid is False
    assert any("non-positive" in e for e in res_zero.errors)


def test_chunker_preserves_page_boundaries() -> None:
    """Verifies that MarkdownChunker extracts granular page numbers from page boundary comments."""
    chunker = MarkdownChunker(target_chunk_chars=300, overlap_chars=50)
    raw_md = """---
source_id: test_doc
title: "Test Document"
page_start: 1
page_end: 10
---

# Section 1

<!-- Page 1 (PDF 10) -->

This is paragraph on page one of the paper. It describes initial concepts.

<!-- Page 2 (PDF 11) -->

This is the second page. It describes mutation and recombination.
"""
    chunks = chunker.chunk_text(raw_md, source_id="test_doc")
    assert len(chunks) >= 1

    # Check that chunks captured specific pages from the comments
    pages_found = [c.metadata.get("page_start_printed") for c in chunks]
    assert any(p in (1, 2) for p in pages_found)


def test_source_mismatch_rejected_by_validator(
    citation_manager: CitationManager,
    source_manager: SourceManager,
) -> None:
    """Verifies that a citation pointing to a chunk from a different source is rejected."""
    chunk = KnowledgeChunk(
        chunk_id="eiben_smith_2015_ch03_0001",
        source_id="eiben_smith_2015_ch03",
        content="Authentic text",
    )
    # Tampered citation claiming to be from GECCO paper but referencing textbook chunk
    tampered_cit = Citation(
        source_id="gecco_2025_karns_desell_async_ea",
        chunk_id="eiben_smith_2015_ch03_0001",
    )

    res = citation_manager.validate_citation_integrity(
        citation=tampered_cit,
        valid_chunk=chunk,
        source_manager=source_manager,
    )
    assert res.is_valid is False
    assert res.chunk_valid is False
    assert any("does not match" in e for e in res.errors)
