"""BM25 Sparse Retrieval module for EvoAcademy (Phase 7).

Provides domain-aware tokenization preserving Evolutionary Computation (EC)
acronyms, operators, and equations, alongside a pure-Python, deterministic
BM25Okapi index and a BaseRetriever-compliant BM25Retriever.
"""

from collections import Counter
import json
import math
from pathlib import Path
import re
from typing import Any, Optional

from app.core.config import settings
from app.knowledge.retriever import BaseRetriever
from app.models.knowledge import KnowledgeChunk
from app.models.query import Query


# Non-domain general English stopwords to reduce noise without stripping EC vocabulary
DEFAULT_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "could", "did", "do", "does", "doing", "down",
    "during", "each", "few", "for", "from", "further", "had", "has", "have",
    "having", "he", "her", "here", "hers", "herself", "him", "himself", "his",
    "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me",
    "more", "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on",
    "once", "only", "or", "other", "our", "ours", "ourselves", "out", "over",
    "own", "same", "she", "should", "so", "some", "such", "than", "that", "the",
    "their", "theirs", "them", "themselves", "then", "there", "these", "they",
    "this", "those", "through", "to", "too", "under", "until", "up", "very",
    "was", "we", "were", "what", "when", "where", "which", "while", "who", "whom",
    "why", "will", "with", "you", "your", "yours", "yourself", "yourselves",
}


class ECBM25Tokenizer:
    """Domain-aware tokenizer preserving Evolutionary Computation identifiers.

    Preserves compound tokens with punctuation such as:
    - (1+1)-ES, (mu, lambda)-ES, (1,lambda)-ES
    - NSGA-II, NSGA-III, CMA-ES, MOEA/D
    - 1/5th success rule
    - Operators: SBX, PMX, bit-flip, real-valued, multi-objective
    - Benchmarks: Rastrigin, Ackley, OneMax, Sphere, Griewank
    """

    def __init__(self, stopwords: Optional[set[str]] = None, lowercase: bool = True) -> None:
        self.stopwords = stopwords if stopwords is not None else DEFAULT_STOPWORDS
        self.lowercase = lowercase

        # Ordered regex pattern capturing technical compound entities before general words
        self._pattern = re.compile(
            r"(\(\s*[\d\w\+\-\*\/,\s]+\s*\)\s*-\s*[a-zA-Z]+)"  # e.g. (1+1)-ES, (mu+lambda)-ES
            r"|([a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)+)"              # e.g. NSGA-II, CMA-ES, bit-flip
            r"|(\d+\/\d+(?:th|st|nd|rd)?)"                     # e.g. 1/5th rule, 1/5
            r"|([a-zA-Z0-9_]+)",                               # general alphanumeric words
            re.IGNORECASE,
        )

    def tokenize(self, text: str, include_constituents: bool = True) -> list[str]:
        """Tokenize text into a sequence of normalized term tokens.

        Args:
            text: Raw input string.
            include_constituents: When True, compound tokens like 'nsga-ii'
                emit both the compound token and sub-tokens ['nsga', 'ii']
                to maximize both exact-match IDF and partial-query recall.

        Returns:
            List of normalized string tokens.
        """
        if not text:
            return []

        tokens: list[str] = []
        matches = self._pattern.finditer(text)

        for match in matches:
            raw_token = match.group(0)
            token = raw_token.strip()

            if self.lowercase:
                token = token.lower()

            # Normalize spaces inside parenthesis expressions like "( 1 + 1 ) - es" -> "(1+1)-es"
            if token.startswith("(") and "-es" in token:
                token = re.sub(r"\s+", "", token)

            # Skip pure stopwords only if not a compound technical identifier
            if "-" not in token and "(" not in token and "/" not in token and token in self.stopwords:
                continue

            tokens.append(token)

            # If compound identifier, optionally emit constituent words
            if include_constituents and ("-" in token or "/" in token or "(" in token):
                sub_parts = re.findall(r"[a-zA-Z0-9]+", token)
                for part in sub_parts:
                    if part not in self.stopwords and len(part) > 1 and part != token:
                        tokens.append(part)

        return tokens


class BM25Index:
    """In-memory, serializable BM25Okapi search index.

    Calculates term relevance with Robertson-Spärck Jones IDF:
        IDF(q) = ln( 1 + (N - n(q) + 0.5) / (n(q) + 0.5) )
    And standard BM25 score saturation:
        score = sum( IDF(q) * (f(q, D) * (k1 + 1)) / (f(q, D) + k1 * (1 - b + b * (|D| / avgdl))) )
    """

    def __init__(
        self,
        k1: float = 1.5,
        b: float = 0.75,
        tokenizer: Optional[ECBM25Tokenizer] = None,
    ) -> None:
        self.k1 = k1
        self.b = b
        self.tokenizer = tokenizer or ECBM25Tokenizer()

        self.doc_count: int = 0
        self.total_tokens: int = 0
        self.avgdl: float = 0.0

        # Mappings: chunk_id -> KnowledgeChunk
        self.chunks: dict[str, KnowledgeChunk] = {}
        # Mappings: chunk_id -> document length
        self.doc_lengths: dict[str, int] = {}
        # Mappings: chunk_id -> Counter({term: count})
        self.doc_term_freqs: dict[str, Counter[str]] = {}
        # Mappings: term -> document frequency (count of docs containing term)
        self.doc_freqs: dict[str, int] = Counter()

    def add_chunk(self, chunk: KnowledgeChunk) -> None:
        """Indexes a single KnowledgeChunk into the BM25 index."""
        # If chunk already indexed with same ID, remove old version first
        if chunk.chunk_id in self.chunks:
            self.delete_chunk(chunk.chunk_id)

        tokens = self.tokenizer.tokenize(chunk.content)
        doc_len = len(tokens)
        term_counts = Counter(tokens)

        self.chunks[chunk.chunk_id] = chunk
        self.doc_lengths[chunk.chunk_id] = doc_len
        self.doc_term_freqs[chunk.chunk_id] = term_counts

        for term in term_counts.keys():
            self.doc_freqs[term] = self.doc_freqs.get(term, 0) + 1

        self.doc_count += 1
        self.total_tokens += doc_len
        self.avgdl = (self.total_tokens / self.doc_count) if self.doc_count > 0 else 0.0

    def add_chunks(self, chunks: list[KnowledgeChunk]) -> list[str]:
        """Indexes a collection of KnowledgeChunk instances."""
        indexed_ids: list[str] = []
        for chunk in chunks:
            self.add_chunk(chunk)
            indexed_ids.append(chunk.chunk_id)
        return indexed_ids

    def delete_chunk(self, chunk_id: str) -> bool:
        """Removes a chunk from the index by chunk_id."""
        if chunk_id not in self.chunks:
            return False

        old_len = self.doc_lengths.pop(chunk_id, 0)
        old_freqs = self.doc_term_freqs.pop(chunk_id, Counter())
        self.chunks.pop(chunk_id, None)

        for term in old_freqs.keys():
            if term in self.doc_freqs:
                self.doc_freqs[term] -= 1
                if self.doc_freqs[term] <= 0:
                    del self.doc_freqs[term]

        self.doc_count -= 1
        self.total_tokens -= old_len
        self.avgdl = (self.total_tokens / self.doc_count) if self.doc_count > 0 else 0.0
        return True

    def delete_by_source(self, source_id: str) -> int:
        """Removes all chunks associated with a specific source_id."""
        to_delete = [
            cid for cid, chunk in self.chunks.items() if chunk.source_id == source_id
        ]
        for cid in to_delete:
            self.delete_chunk(cid)
        return len(to_delete)

    def idf(self, term: str) -> float:
        """Calculate Robertson-Spärck Jones IDF with non-negative smoothing."""
        n_q = self.doc_freqs.get(term, 0)
        if n_q == 0:
            return 0.0
        # Formula: ln( 1 + (N - n(q) + 0.5) / (n(q) + 0.5) )
        numerator = self.doc_count - n_q + 0.5
        denominator = n_q + 0.5
        return math.log(1.0 + (numerator / denominator))

    def search(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[tuple[KnowledgeChunk, float]]:
        """Searches index for matching chunks scored by BM25.

        Args:
            query: User search string.
            top_k: Maximum number of matches to return.
            filters: Optional metadata filters (e.g. {'source_id': '...'}).

        Returns:
            List of (KnowledgeChunk, bm25_score) tuples sorted descending by score.
        """
        query_text = query.strip()
        if not query_text or self.doc_count == 0 or top_k <= 0:
            return []

        query_tokens = self.tokenizer.tokenize(query_text, include_constituents=False)
        if not query_tokens:
            return []

        scores: dict[str, float] = {}
        avgdl = self.avgdl if self.avgdl > 0 else 1.0

        for term in query_tokens:
            idf_val = self.idf(term)
            if idf_val <= 0.0:
                continue

            for cid, term_counts in self.doc_term_freqs.items():
                freq = term_counts.get(term, 0)
                if freq == 0:
                    continue

                doc_len = self.doc_lengths.get(cid, 0)
                # BM25 term weight
                tf_component = freq * (self.k1 + 1.0)
                len_norm = self.k1 * (1.0 - self.b + self.b * (doc_len / avgdl))
                term_score = idf_val * (tf_component / (freq + len_norm))

                scores[cid] = scores.get(cid, 0.0) + term_score

        if not scores:
            return []

        # Apply metadata filters if provided
        filtered_scores = scores
        if filters:
            filtered_scores = {}
            for cid, score in scores.items():
                chunk = self.chunks[cid]
                matches = True
                for fk, fv in filters.items():
                    if fk == "source_id" and chunk.source_id != fv:
                        matches = False
                        break
                    elif chunk.metadata.get(fk) != fv:
                        matches = False
                        break
                if matches:
                    filtered_scores[cid] = score

        # Sort descending by score, tie-breaking stably by chunk_id
        ranked = sorted(
            filtered_scores.items(),
            key=lambda item: (-item[1], item[0]),
        )

        results: list[tuple[KnowledgeChunk, float]] = []
        for cid, score in ranked[:top_k]:
            results.append((self.chunks[cid], round(score, 4)))

        return results

    def save(self, file_path: str | Path) -> None:
        """Serializes BM25 index and chunk repository to JSON on disk."""
        target = Path(file_path)
        target.parent.mkdir(parents=True, exist_ok=True)

        serialized_chunks = {
            cid: chunk.model_dump(mode="json")
            for cid, chunk in self.chunks.items()
        }

        data = {
            "version": "1.0",
            "k1": self.k1,
            "b": self.b,
            "doc_count": self.doc_count,
            "total_tokens": self.total_tokens,
            "avgdl": self.avgdl,
            "doc_lengths": self.doc_lengths,
            "doc_freqs": dict(self.doc_freqs),
            "chunks": serialized_chunks,
        }

        with open(target, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @classmethod
    def load(cls, file_path: str | Path) -> "BM25Index":
        """Loads and deserializes a BM25Index from a JSON file."""
        target = Path(file_path)
        if not target.exists():
            raise FileNotFoundError(f"BM25 index file not found at: {target}")

        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)

        index = cls(k1=data.get("k1", 1.5), b=data.get("b", 0.75))
        index.doc_count = data.get("doc_count", 0)
        index.total_tokens = data.get("total_tokens", 0)
        index.avgdl = data.get("avgdl", 0.0)
        index.doc_lengths = data.get("doc_lengths", {})
        index.doc_freqs = Counter(data.get("doc_freqs", {}))

        raw_chunks = data.get("chunks", {})
        for cid, cdict in raw_chunks.items():
            chunk = KnowledgeChunk.model_validate(cdict)
            index.chunks[cid] = chunk
            # Reconstruct term frequencies from text content
            tokens = index.tokenizer.tokenize(chunk.content)
            index.doc_term_freqs[cid] = Counter(tokens)

        return index

    @classmethod
    def build_from_store(
        cls,
        store: Any,
        k1: float = 1.5,
        b: float = 0.75,
        tokenizer: Optional[ECBM25Tokenizer] = None,
    ) -> "BM25Index":
        """Builds a BM25Index by loading all indexed chunks from a knowledge store."""
        index = cls(k1=k1, b=b, tokenizer=tokenizer)
        if hasattr(store, "get_all_chunks"):
            chunks = store.get_all_chunks()
            index.add_chunks(chunks)
        return index


class BM25Retriever(BaseRetriever):
    """Concrete sparse BM25 retriever conforming to BaseRetriever interface.

    Supports on-demand index creation, disk persistence, and graceful empty corpora.
    """

    def __init__(
        self,
        index: Optional[BM25Index] = None,
        persist_path: Optional[str] = None,
        top_k: int = 5,
        min_score: float = 0.0,
    ) -> None:
        self._index = index
        self.persist_path = persist_path or getattr(settings.knowledge, "bm25_persist_path", "data/bm25/bm25_index.json")
        self.top_k = top_k
        self.min_score = min_score

    @property
    def index(self) -> BM25Index:
        """Lazily loads persisted index or creates a fresh empty index."""
        if self._index is None:
            if self.persist_path and Path(self.persist_path).exists():
                self._index = BM25Index.load(self.persist_path)
            else:
                self._index = BM25Index()
        return self._index

    def retrieve(
        self,
        query: str | Query,
        top_k: Optional[int] = None,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Execute BM25 sparse search and return grounded KnowledgeChunk models."""
        query_text = query.text if isinstance(query, Query) else str(query)
        limit = top_k if top_k is not None else self.top_k

        if limit <= 0 or not query_text.strip():
            return []

        scored_results = self.index.search(
            query=query_text,
            top_k=limit,
            filters=filters,
        )

        chunks: list[KnowledgeChunk] = []
        for rank_idx, (chunk, score) in enumerate(scored_results, start=1):
            if score < self.min_score:
                continue

            # Clone chunk to avoid mutating in-memory index copy
            chunk_copy = chunk.model_copy(deep=True)
            chunk_copy.metadata["bm25_score"] = score
            chunk_copy.metadata["bm25_rank"] = rank_idx
            chunk_copy.metadata["retrieval_mode"] = "bm25"
            # Ensure similarity_score key is present for EvidenceAssessor
            chunk_copy.metadata["score"] = score
            chunks.append(chunk_copy)

        return chunks
