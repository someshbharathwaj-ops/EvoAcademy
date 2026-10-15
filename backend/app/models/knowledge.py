"""Knowledge domain models representing curated references and indexed chunks.

Models sources, text chunks, and citations used to ground the mentor surrogate's answers.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


class SourceType(str, Enum):
    """Categorization of validated knowledge artifacts in Evolutionary Computation."""

    TEXTBOOK = "TEXTBOOK"
    RESEARCH_PAPER = "RESEARCH_PAPER"
    PEER_REVIEWED_PAPER = "RESEARCH_PAPER"
    CONFERENCE_PROCEEDING = "CONFERENCE_PROCEEDING"
    JOURNAL_ARTICLE = "JOURNAL_ARTICLE"
    SURVEY = "SURVEY"
    DOCUMENTATION = "DOCUMENTATION"
    BENCHMARK_RESULT = "BENCHMARK_RESULT"
    DATASET = "DATASET"
    VERIFIED_EXAMPLE = "VERIFIED_EXAMPLE"


class KnowledgeSource(BaseModel):
    """Metadata representing a primary or secondary research source.

    Attributes:
        source_id: Unique deterministic or generated source identifier.
        title: Title of publication, paper, or textbook.
        source_type: Category of literature or material.
        authors: List of authors/editors.
        publication_year: Year of publication.
        publisher_or_journal: Publication outlet or academic press.
        doi: Digital Object Identifier.
        isbn: International Standard Book Number.
        url: Canonical web URL.
        license: Content license (e.g., CC-BY-4.0).
        version: Version identifier for tracking revisions and updates.
        date_added: Ingestion timestamp.
        date_verified: Timestamp when source factual accuracy was verified.
        metadata: Additional metadata (e.g., bibtex, conference name, impact factor).
    """

    source_id: str
    title: str
    source_type: SourceType = SourceType.TEXTBOOK
    authors: list[str] = Field(default_factory=list)
    publication_year: Optional[int] = None
    publisher_or_journal: Optional[str] = None
    doi: Optional[str] = None
    isbn: Optional[str] = None
    url: Optional[str] = None
    license: Optional[str] = None
    provenance: Optional[str] = None
    author: Optional[str] = None
    version: str = "1.0.0"
    total_pages: Optional[int] = None
    date_added: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    date_verified: Optional[datetime] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeChunk(BaseModel):
    """A granular, indexed excerpt of a knowledge source for retrieval and grounding.

    Attributes:
        chunk_id: Unique deterministic chunk identifier.
        source_id: Reference back to the parent KnowledgeSource.
        source_title: Human-readable title of the source document.
        topic: Domain topic (e.g., 'differential_evolution_mutation_strategies').
        section_path: Hierarchical headings path (e.g. ['Fundamentals', 'Crossover']).
        content: Extracted textual content or mathematical formulation.
        chunk_index: 0-indexed position within parent source document.
        content_hash: SHA-256 hash of the content for deduplication and change detection.
        embedding: Vector representation of chunk content.
        metadata: Granular indexing metadata (e.g., line_start, line_end, license).
    """

    chunk_id: str
    source_id: str
    source_title: str = ""
    topic: str = "general"
    section_path: list[str] = Field(default_factory=list)
    content: str
    chunk_index: int = 0
    content_hash: str = ""
    embedding: Optional[list[float]] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    page_start_printed: Optional[int] = None
    page_end_printed: Optional[int] = None
    page_start_pdf: Optional[int] = None
    page_end_pdf: Optional[int] = None
    printed_page: Optional[int] = None
    pdf_page: Optional[int] = None
    page_label: Optional[str] = None

    @field_validator("section_path", mode="before")
    @classmethod
    def normalize_section_path(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            if not v:
                return []
            if " > " in v:
                return [s.strip() for s in v.split(" > ") if s.strip()]
            if "/" in v:
                return [s.strip() for s in v.split("/") if s.strip()]
            return [v.strip()]
        if isinstance(v, list):
            return [str(x) for x in v]
        return []


class Citation(BaseModel):
    """Attribution linkage anchoring an answer claim to a verified source chunk.

    Attributes:
        source_id: Identifier of the source.
        chunk_id: Optional identifier of the specific chunk referenced.
        formatted_citation: Formatted human-readable citation (e.g., IEEE or APA).
        confidence: Grounding confidence score [0.0 - 1.0].
        title: Human-readable title of referenced source.
        section: Section path where chunk was found.
        relevant_text: Excerpt text snippet.
        relevance_score: Retrieval relevance / similarity score.
    """

    source_id: str
    chunk_id: Optional[str] = None
    formatted_citation: str = ""
    confidence: float = 1.0
    title: Optional[str] = None
    section: Optional[str] = None
    relevant_text: Optional[str] = None
    relevance_score: Optional[float] = None
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    page_start_printed: Optional[int] = None
    page_end_printed: Optional[int] = None
    page_start_pdf: Optional[int] = None
    page_end_pdf: Optional[int] = None
    printed_page: Optional[int] = None
    pdf_page: Optional[int] = None
    page_label: Optional[str] = None


class CitationValidationResult(BaseModel):
    """Integrity evaluation result for a citation."""

    is_valid: bool
    source_valid: bool
    chunk_valid: bool
    page_valid: bool
    section_valid: bool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    @property
    def issues(self) -> list[str]:
        """Consolidated list of errors and warnings."""
        return self.errors + self.warnings
