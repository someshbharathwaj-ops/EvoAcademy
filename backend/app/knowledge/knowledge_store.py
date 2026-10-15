"""Knowledge store interface and ChromaDB persistent storage implementation.

Abstracts physical storage layers from domain logic, managing vector indices
and relational metadata for evolutionary computation knowledge.
"""

from abc import ABC, abstractmethod
import json
from pathlib import Path
from typing import Any, Optional

from app.models.knowledge import KnowledgeChunk, KnowledgeSource


class BaseKnowledgeStore(ABC):
    """Abstract interface for storing and querying evolutionary knowledge assets."""

    @abstractmethod
    def add_source(self, source: KnowledgeSource) -> str:
        """Register a validated knowledge source into the catalog."""
        raise NotImplementedError

    @abstractmethod
    def add_chunks(
        self,
        chunks: list[KnowledgeChunk],
        embeddings: Optional[list[list[float]]] = None,
    ) -> list[str]:
        """Index a batch of knowledge chunks with embedding vectors and metadata."""
        raise NotImplementedError

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Perform vector similarity search over indexed chunks."""
        raise NotImplementedError

    def get_all_chunks(self) -> list[KnowledgeChunk]:
        """Retrieve all indexed chunks from the catalog."""
        return []


def _flatten_metadata(meta: dict[str, Any]) -> dict[str, Any]:
    """ChromaDB metadata values must be str, int, float, or bool.

    Serializes any nested dictionaries, lists, or custom types to JSON strings.
    """
    flat: dict[str, Any] = {}
    for key, value in meta.items():
        if value is None:
            continue
        if isinstance(value, (str, int, float, bool)):
            flat[key] = value
        elif isinstance(value, (list, dict)):
            flat[key] = json.dumps(value)
        else:
            flat[key] = str(value)
    return flat


def _unflatten_metadata(meta: dict[str, Any]) -> dict[str, Any]:
    """Restores serialized JSON structures from ChromaDB metadata."""
    unflat: dict[str, Any] = {}
    for key, value in meta.items():
        if isinstance(value, str):
            if (value.startswith("{") and value.endswith("}")) or (
                value.startswith("[") and value.endswith("]")
            ):
                try:
                    unflat[key] = json.loads(value)
                    continue
                except (json.JSONDecodeError, ValueError):
                    pass
        unflat[key] = value
    return unflat


def _build_chunk_from_meta(
    chunk_id: str,
    content: str,
    meta: dict[str, Any],
    embedding: Optional[list[float]] = None,
) -> KnowledgeChunk:
    """Instantiate KnowledgeChunk model preserving all section, source, and page metadata."""
    sec = meta.get("section_path", [])
    if isinstance(sec, str):
        sec = [sec] if sec else []
    return KnowledgeChunk(
        chunk_id=chunk_id,
        source_id=meta.get("source_id", ""),
        source_title=meta.get("source_title", ""),
        section_path=sec,
        content=content,
        chunk_index=meta.get("chunk_index", 0),
        content_hash=meta.get("content_hash", ""),
        metadata=meta,
        embedding=embedding,
        page_start=meta.get("page_start"),
        page_end=meta.get("page_end"),
        page_start_printed=meta.get("page_start_printed"),
        page_end_printed=meta.get("page_end_printed"),
        page_start_pdf=meta.get("page_start_pdf"),
        page_end_pdf=meta.get("page_end_pdf"),
        printed_page=meta.get("printed_page"),
        pdf_page=meta.get("pdf_page"),
        page_label=meta.get("page_label"),
    )


class KnowledgeStore(BaseKnowledgeStore):
    """Persistent local ChromaDB storage orchestrator.

    Key characteristics:
    - Zero import-time side effects: Does not initialize ChromaDB or connect
      to storage until explicitly invoked.
    - Fully configurable persistence paths and collection names.
    - Idempotent: Uses stable chunk IDs and content hashes to avoid duplicate chunks.
    - Graceful empty handling: Safely returns empty lists when collection has no documents.
    """

    def __init__(
        self,
        persist_dir: str = "data/chroma_db",
        collection_name: str = "evolutionary_knowledge",
        connection_uri: Optional[str] = None,
    ) -> None:
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self.connection_uri = connection_uri
        self._client: Any = None
        self._collection: Any = None
        self._sources: dict[str, KnowledgeSource] = {}

    def _get_collection(self) -> Any:
        """Lazily initialize persistent client and collection."""
        if self._collection is None:
            Path(self.persist_dir).mkdir(parents=True, exist_ok=True)
            import chromadb

            self._client = chromadb.PersistentClient(path=self.persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def add_source(self, source: KnowledgeSource) -> str:
        """Register a validated knowledge source into the catalog."""
        self._sources[source.source_id] = source
        return source.source_id

    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        """Retrieve registered knowledge source by source_id."""
        return self._sources.get(source_id)

    def count(self) -> int:
        """Return the total number of chunks indexed in the collection."""
        collection = self._get_collection()
        return collection.count()

    def add_chunks(
        self,
        chunks: list[KnowledgeChunk],
        embeddings: Optional[list[list[float]]] = None,
    ) -> list[str]:
        """Index a batch of knowledge chunks into ChromaDB.

        Idempotent: Uses collection.upsert() with stable chunk_ids.
        Detects if embeddings are provided via chunk.embedding or explicitly.

        Args:
            chunks: List of KnowledgeChunk models.
            embeddings: Optional list of vector embeddings matching chunk order.

        Returns:
            List of indexed chunk IDs.
        """
        if not chunks:
            return []

        collection = self._get_collection()

        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict[str, Any]] = []
        vectors: list[list[float]] = []

        for idx, chunk in enumerate(chunks):
            # Resolve vector
            vec: Optional[list[float]] = None
            if embeddings is not None and idx < len(embeddings):
                vec = embeddings[idx]
            elif chunk.embedding is not None:
                vec = chunk.embedding

            if vec is None:
                raise ValueError(
                    f"Chunk '{chunk.chunk_id}' has no embedding vector provided."
                )

            # Build metadata dict
            meta: dict[str, Any] = {
                "source_id": chunk.source_id,
                "source_title": chunk.source_title,
                "section_path": chunk.section_path,
                "chunk_index": chunk.chunk_index,
                "content_hash": chunk.content_hash,
            }
            if chunk.metadata:
                for k, v in chunk.metadata.items():
                    if k not in meta:
                        meta[k] = v

            # Ensure page attributes are explicitly preserved in metadata
            for page_attr in (
                "page_start", "page_end", "page_start_printed", "page_end_printed",
                "page_start_pdf", "page_end_pdf", "printed_page", "pdf_page", "page_label"
            ):
                attr_val = getattr(chunk, page_attr, None)
                if attr_val is not None and page_attr not in meta:
                    meta[page_attr] = attr_val

            flat_meta = _flatten_metadata(meta)

            ids.append(chunk.chunk_id)
            documents.append(chunk.content)
            metadatas.append(flat_meta)
            vectors.append(vec)

        collection.upsert(
            ids=ids,
            embeddings=vectors,
            metadatas=metadatas,
            documents=documents,
        )

        return ids

    def get_chunk(self, chunk_id: str) -> Optional[KnowledgeChunk]:
        """Retrieve a specific chunk by chunk_id."""
        collection = self._get_collection()
        res = collection.get(
            ids=[chunk_id],
            include=["documents", "metadatas", "embeddings"],
        )
        if not res or not res.get("ids") or len(res["ids"]) == 0:
            return None

        raw_meta = res["metadatas"][0] if res.get("metadatas") else {}
        meta = _unflatten_metadata(raw_meta)
        content = res["documents"][0] if res.get("documents") else ""
        raw_embeddings = res.get("embeddings")
        embedding = None
        if raw_embeddings is not None and len(raw_embeddings) > 0 and raw_embeddings[0] is not None:
            embedding = list(raw_embeddings[0])

        return _build_chunk_from_meta(
            chunk_id=chunk_id,
            content=content,
            meta=meta,
            embedding=embedding,
        )

    def get_chunks_by_source(self, source_id: str) -> list[KnowledgeChunk]:
        """Retrieve all indexed chunks associated with a specific source_id."""
        collection = self._get_collection()
        res = collection.get(
            where={"source_id": source_id},
            include=["documents", "metadatas"],
        )
        if not res or not res.get("ids"):
            return []

        chunks: list[KnowledgeChunk] = []
        for i, cid in enumerate(res["ids"]):
            raw_meta = res["metadatas"][i] if res.get("metadatas") else {}
            meta = _unflatten_metadata(raw_meta)
            if "source_id" not in meta:
                meta["source_id"] = source_id
            content = res["documents"][i] if res.get("documents") else ""
            chunks.append(
                _build_chunk_from_meta(
                    chunk_id=cid,
                    content=content,
                    meta=meta,
                )
            )
        # Sort by chunk_index
        chunks.sort(key=lambda c: c.chunk_index)
        return chunks

    def get_all_chunks(self) -> list[KnowledgeChunk]:
        """Retrieve all indexed chunks from the collection."""
        collection = self._get_collection()
        if collection.count() == 0:
            return []
        res = collection.get(include=["documents", "metadatas", "embeddings"])
        if not res or not res.get("ids"):
            return []

        chunks: list[KnowledgeChunk] = []
        ids = res["ids"]
        docs = res.get("documents") or []
        metas = res.get("metadatas") or []
        embeddings = res.get("embeddings")

        for i, cid in enumerate(ids):
            raw_meta = metas[i] if i < len(metas) else {}
            meta = _unflatten_metadata(raw_meta)
            content = docs[i] if i < len(docs) else ""
            emb = None
            if embeddings is not None and i < len(embeddings) and embeddings[i] is not None:
                emb = list(embeddings[i])

            chunks.append(
                _build_chunk_from_meta(
                    chunk_id=cid,
                    content=content,
                    meta=meta,
                    embedding=emb,
                )
            )
        return chunks

    def delete_chunks(self, chunk_ids: list[str]) -> int:
        """Delete specific chunks by their IDs."""
        if not chunk_ids:
            return 0
        collection = self._get_collection()
        initial_count = collection.count()
        collection.delete(ids=chunk_ids)
        return max(0, initial_count - collection.count())

    def delete_by_source(self, source_id: str) -> int:
        """Delete all chunks belonging to a given source_id."""
        collection = self._get_collection()
        existing = collection.get(where={"source_id": source_id})
        if not existing or not existing.get("ids"):
            return 0
        ids_to_delete = existing["ids"]
        collection.delete(ids=ids_to_delete)
        return len(ids_to_delete)

    def list_sources(self) -> list[str]:
        """List distinct source_ids currently indexed in the store."""
        collection = self._get_collection()
        if collection.count() == 0:
            return []
        res = collection.get(include=["metadatas"])
        if not res or not res.get("metadatas"):
            return []
        sources = set()
        for meta in res["metadatas"]:
            if meta and "source_id" in meta:
                sources.add(meta["source_id"])
        return sorted(list(sources))

    def search(
        self,
        query_vector: list[float],
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Perform vector similarity search over indexed chunks.

        Cosine similarity score is computed as max(0.0, 1.0 - distance),
        with distance originating from ChromaDB's cosine distance space.
        """
        collection = self._get_collection()
        if collection.count() == 0:
            return []

        actual_k = min(top_k, collection.count())
        if actual_k <= 0:
            return []

        where_clause = filters if filters else None

        results = collection.query(
            query_embeddings=[query_vector],
            n_results=actual_k,
            where=where_clause,
            include=["documents", "metadatas", "distances"],
        )

        chunks: list[KnowledgeChunk] = []
        if not results or not results.get("ids") or len(results["ids"]) == 0:
            return []

        ids = results["ids"][0]
        docs = results["documents"][0] if results.get("documents") else []
        metas = results["metadatas"][0] if results.get("metadatas") else []
        distances = results["distances"][0] if results.get("distances") else []

        for i, cid in enumerate(ids):
            raw_meta = metas[i] if i < len(metas) else {}
            meta = _unflatten_metadata(raw_meta)
            content = docs[i] if i < len(docs) else ""
            dist = distances[i] if i < len(distances) else 1.0

            # For cosine distance (in [0, 2]), similarity is 1.0 - distance
            similarity = max(0.0, 1.0 - dist)
            meta["similarity_score"] = round(similarity, 4)
            meta["distance"] = round(dist, 4)

            chunks.append(
                _build_chunk_from_meta(
                    chunk_id=cid,
                    content=content,
                    meta=meta,
                )
            )

        return chunks
