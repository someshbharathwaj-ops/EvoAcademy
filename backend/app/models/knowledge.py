"""Knowledge domain models representing curated references and indexed chunks.

Models sources, text chunks, and citations used to ground the mentor surrogate's answers.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    """Categorization of validated knowledge artifacts in Evolutionary Computation."""

    TEXTBOOK = "TEXTBOOK"
    RESEARCH_PAPER = "RESEARCH_PAPER"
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
        url: Digital object identifier (DOI) link or canonical URL.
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
    url: Optional[str] = None
    version: str = "1.0.0"
    date_added: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    date_verified: Optional[datetime] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeChunk(BaseModel):
    """A granular, indexed excerpt of a knowledge source for retrieval and grounding.

    Attributes:
        chunk_id: Unique chunk identifier.
        source_id: Reference back to the parent KnowledgeSource.
        topic: Domain topic (e.g., 'differential_evolution_mutation_strategies').
        content: Extracted textual content or mathematical formulation.
        metadata: Granular indexing metadata (e.g., section, page, embedding_id).
    """

    chunk_id: str
    source_id: str
    topic: str
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    """Attribution linkage anchoring an answer claim to a verified source chunk.

    Attributes:
        source_id: Identifier of the source.
        chunk_id: Optional identifier of the specific chunk referenced.
        formatted_citation: Formatted human-readable citation (e.g., IEEE or APA).
        confidence: Grounding confidence score [0.0 - 1.0].
    """

    source_id: str
    chunk_id: Optional[str] = None
    formatted_citation: str
    confidence: float = 1.0
