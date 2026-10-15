"""Unit tests for SourceManager and CitationManager."""

import pytest
from app.knowledge.citation_manager import CitationManager
from app.knowledge.source_manager import SourceManager
from app.models.knowledge import KnowledgeChunk, KnowledgeSource, SourceType


def test_source_manager_lifecycle(tmp_path) -> None:
    """Ensure SourceManager registers, saves, retrieves, and filters sources."""
    meta_path = tmp_path / "sources.json"
    mgr = SourceManager(metadata_path=str(meta_path))

    s1 = KnowledgeSource(
        source_id="de_storn_1997",
        title="Differential Evolution – A Simple and Efficient Heuristic for Global Optimization",
        source_type=SourceType.PEER_REVIEWED_PAPER,
        authors=["Rainer Storn", "Kenneth Price"],
        publication_year=1997,
        publisher_or_journal="Journal of Global Optimization",
        doi="10.1023/A:1008202821328",
    )
    s2 = KnowledgeSource(
        source_id="ga_doc",
        title="Genetic Algorithm Primer",
        source_type=SourceType.DOCUMENTATION,
        authors=["EvoAcademy Team"],
        publication_year=2026,
    )

    mgr.register_source(s1)
    mgr.register_source(s2)

    assert mgr.get_source("de_storn_1997") is not None
    assert mgr.get_source("de_storn_1997").title == s1.title
    assert mgr.get_source("unknown_id") is None

    # Filter by source type
    papers = mgr.list_sources(SourceType.PEER_REVIEWED_PAPER)
    assert len(papers) == 1
    assert papers[0].source_id == "de_storn_1997"

    docs = mgr.list_sources(SourceType.DOCUMENTATION)
    assert len(docs) == 1
    assert docs[0].source_id == "ga_doc"

    # Persistence verification: reload from disk
    mgr_reloaded = SourceManager(metadata_path=str(meta_path))
    assert mgr_reloaded.get_source("de_storn_1997") is not None


def test_citation_manager_formatting() -> None:
    """Ensure CitationManager formats sources across IEEE, APA, and ACM styles."""
    mgr = CitationManager()
    source = KnowledgeSource(
        source_id="deb_nsga2",
        title="A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II",
        source_type=SourceType.PEER_REVIEWED_PAPER,
        authors=["K. Deb", "A. Pratap", "S. Agarwal", "T. Meyarivan"],
        publication_year=2002,
        publisher_or_journal="IEEE Transactions on Evolutionary Computation",
        doi="10.1109/4235.996017",
    )

    ieee = mgr.format_citation(source, style="IEEE")
    assert "K. Deb, A. Pratap, S. Agarwal, T. Meyarivan" in ieee
    assert '"A Fast and Elitist Multiobjective Genetic Algorithm: NSGA-II"' in ieee
    assert "2002" in ieee
    assert "doi: 10.1109/4235.996017" in ieee

    apa = mgr.format_citation(source, style="APA")
    assert "(2002)" in apa
    assert "doi: 10.1109/4235.996017" in apa

    acm = mgr.format_citation(source, style="ACM")
    assert "2002." in acm


def test_citation_manager_build_citations() -> None:
    """Ensure build_citations converts KnowledgeChunk instances into verified Citations."""
    mgr = CitationManager()
    chunks = [
        KnowledgeChunk(
            chunk_id="chk_001",
            source_id="src_01",
            source_title="Canonical GA",
            section_path="Fundamentals > Operators",
            content="Roulette wheel selection assigns probabilities proportional to fitness.",
            metadata={"similarity_score": 0.88},
        )
    ]

    citations = mgr.build_citations(chunks)
    assert len(citations) == 1
    cit = citations[0]
    assert cit.chunk_id == "chk_001"
    assert cit.source_id == "src_01"
    assert cit.section == "Fundamentals > Operators"
    assert cit.relevance_score == 0.88
    assert "Roulette wheel selection" in cit.relevant_text
