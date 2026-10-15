"""Source management module for tracking verified Evolutionary Computation literature.

Manages metadata, publication versions, validation dates, and canonical
identifiers (DOI, ISBN, arXiv IDs) for textbooks, papers, and benchmarks.
"""

from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import Optional

from app.models.knowledge import KnowledgeSource, SourceType


class BaseSourceManager(ABC):
    """Abstract interface for managing knowledge source provenance and metadata."""

    @abstractmethod
    def register_source(self, source: KnowledgeSource) -> str:
        """Register a new validated source in the catalog."""
        raise NotImplementedError

    @abstractmethod
    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        """Retrieve source metadata by unique identifier."""
        raise NotImplementedError

    @abstractmethod
    def list_sources(self, source_type: Optional[SourceType] = None) -> list[KnowledgeSource]:
        """List cataloged sources, optionally filtered by source category."""
        raise NotImplementedError


class SourceManager(BaseSourceManager):
    """Manages the lifecycle and provenance of evolutionary algorithm literature sources.

    Persists sources to a local JSON registry file and supports in-memory caching.
    """

    def __init__(self, metadata_path: str = "knowledge_base/metadata/sources.json") -> None:
        self.metadata_path = Path(metadata_path)
        self._sources: dict[str, KnowledgeSource] = {}
        self._load_sources()

    def _load_sources(self) -> None:
        """Loads sources from the metadata JSON file if it exists."""
        if not self.metadata_path.is_file():
            return
        try:
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                for item in data:
                    source = KnowledgeSource.model_validate(item)
                    self._sources[source.source_id] = source
            elif isinstance(data, dict):
                for item in data.values():
                    source = KnowledgeSource.model_validate(item)
                    self._sources[source.source_id] = source
        except Exception:
            # Tolerant against corrupted or empty files
            pass

    def _save_sources(self) -> None:
        """Persists registered sources back to the metadata JSON file."""
        try:
            self.metadata_path.parent.mkdir(parents=True, exist_ok=True)
            data = [s.model_dump(mode="json") for s in self._sources.values()]
            with open(self.metadata_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def register_source(self, source: KnowledgeSource) -> str:
        """Register a new validated source in the catalog."""
        self._sources[source.source_id] = source
        self._save_sources()
        return source.source_id

    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        """Retrieve source metadata by unique identifier."""
        return self._sources.get(source_id)

    def list_sources(self, source_type: Optional[SourceType] = None) -> list[KnowledgeSource]:
        """List cataloged sources, optionally filtered by source category."""
        if source_type is None:
            return list(self._sources.values())
        return [s for s in self._sources.values() if s.source_type == source_type]
