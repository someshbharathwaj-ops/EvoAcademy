"""Source management module for tracking verified Evolutionary Computation literature.

Manages metadata, publication versions, validation dates, and canonical
identifiers (DOI, ISBN, arXiv IDs) for textbooks, papers, and benchmarks.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.models.knowledge import KnowledgeSource, SourceType


class BaseSourceManager(ABC):
    """Abstract interface for managing knowledge source provenance and metadata."""

    @abstractmethod
    def register_source(self, source: KnowledgeSource) -> str:
        """Register a new validated source in the catalog.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError

    @abstractmethod
    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        """Retrieve source metadata by unique identifier.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError

    @abstractmethod
    def list_sources(self, source_type: Optional[SourceType] = None) -> list[KnowledgeSource]:
        """List cataloged sources, optionally filtered by source category.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class SourceManager(BaseSourceManager):
    """Manages the lifecycle and provenance of evolutionary algorithm literature sources.

    Implementation intentionally deferred.
    """

    def __init__(self, metadata_path: str = "knowledge_base/metadata") -> None:
        self.metadata_path = metadata_path

    def register_source(self, source: KnowledgeSource) -> str:
        # TODO: Implement source registration and metadata validation in Phase 2
        raise NotImplementedError("Source registration is deferred.")

    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        # TODO: Implement source lookup in Phase 2
        raise NotImplementedError("Source lookup is deferred.")

    def list_sources(self, source_type: Optional[SourceType] = None) -> list[KnowledgeSource]:
        # TODO: Implement source listing in Phase 2
        raise NotImplementedError("Source listing is deferred.")
