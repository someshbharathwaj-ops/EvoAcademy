"""Evidence sufficiency assessment module.

Evaluates whether retrieved knowledge chunks provide adequate grounding
for the user's inquiry under the classified intent mode.
"""

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.core.config import settings
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType


class EvidenceSufficiency(str, Enum):
    """Categorical rating of retrieved evidence coverage."""

    STRONG = "strong"
    PARTIAL = "partial"
    NONE = "none"


class EvidenceAssessment(BaseModel):
    """Structured result of evidence sufficiency analysis.

    Attributes:
        sufficiency: Categorical rating ('strong', 'partial', 'none').
        chunks: List of usable knowledge chunks.
        top_score: Highest similarity score among retrieved chunks (0.0 if empty).
        relevance_scores: Individual similarity scores of chunks.
        reason: Plain-text explanation of the assessment decision.
        operational_error: Optional error description if retrieval failed operationally.
    """

    sufficiency: EvidenceSufficiency
    chunks: list[KnowledgeChunk] = Field(default_factory=list)
    top_score: float = 0.0
    relevance_scores: list[float] = Field(default_factory=list)
    reason: str = ""
    operational_error: Optional[str] = None

    @property
    def reasoning(self) -> str:
        """Backward-compatible alias for reason."""
        return self.reason

    @property
    def max_score(self) -> float:
        """Backward-compatible alias for top_score."""
        return self.top_score


COMMON_STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "and", "or",
    "is", "are", "was", "were", "be", "been", "what", "how", "why", "can", "i",
    "use", "do", "does", "did", "explain", "describe", "tell", "me", "about",
    "that", "this", "which", "from", "by", "as", "into", "through",
    # Query framing & non-discriminative interrogative modifiers
    "exact", "specific", "detail", "details", "setting", "settings", "used",
    "prove", "proves", "regarding", "results", "empirical", "value", "values",
    "specifications", "specification", "experiment", "experiments", "study", "studies",
    # Pronouns & demonstratives
    "their", "there", "them", "these", "those", "they", "its", "our",
}

KNOWN_CORPUS_AUTHORS = {
    "eiben", "smith", "karns", "desell", "glasmachers", "kenny",
    "rechenberg", "holland", "deb",
}


class EvidenceAssessor:
    """Deterministic, transparent evaluator of retrieved knowledge quality.

    Uses configurable thresholds to categorize evidence coverage into
    strong, partial, or none without invoking external LLMs.
    Distinguishes genuine dense vector proximity, lexical term coverage,
    and reciprocal rank fusion scores to prevent weak single-token lexical matches
    from being falsely categorized as strong evidence.
    """

    def __init__(
        self,
        strong_threshold: Optional[float] = None,
        partial_threshold: Optional[float] = None,
        min_content_length: int = 50,
    ) -> None:
        # Default strong threshold matches configured min_relevance_score
        self.strong_threshold = (
            strong_threshold
            if strong_threshold is not None
            else getattr(settings.knowledge, "min_relevance_score", 0.65)
        )
        self.partial_threshold = (
            partial_threshold if partial_threshold is not None else 0.20
        )
        self.min_content_length = min_content_length

    def _compute_term_coverage(self, query: str, chunk: KnowledgeChunk) -> float:
        """Calculates fraction of non-stopword query terms present in the chunk."""
        import re

        tokens = re.findall(r"\(\d+\+\d+\)-[A-Za-z]+|\b[A-Za-z0-9_\-\+]{3,}\b", query.lower())
        meaningful_tokens = [t for t in tokens if t not in COMMON_STOPWORDS]
        if not meaningful_tokens:
            return 1.0

        content_corpus = (
            chunk.content.lower()
            + " "
            + chunk.source_title.lower()
            + " "
            + " ".join(chunk.section_path).lower()
        )

        # Primary technical entities check:
        # If the query contains specialized named entities / acronyms / chapter specifications
        # (e.g. EvoTorch, CUDA, GPU, AlphaFold, BERT, AdamW, PyTorch, Chapter 25),
        # verify whether at least one is present in the chunk. If none are present,
        # the chunk cannot be about the queried entity.
        specific_ents = [
            e.lower()
            for e in (
                re.findall(r"\bchapter\s+\d+\b", query, re.IGNORECASE)
                + re.findall(r"\b[A-Za-z0-9_]*[A-Z][a-z0-9]+[A-Z][a-zA-Z0-9]*\b", query)
                + re.findall(r"\b[A-Z0-9_\-]{3,}\b", query)
            )
            if e.lower() not in COMMON_STOPWORDS and e.lower() not in {"what", "how", "why", "can", "the"}
        ]
        if specific_ents:
            matched_ents = sum(1 for e in specific_ents if e in content_corpus)
            if matched_ents == 0:
                return 0.0

        # Author-only match check:
        # If the query contains author names and non-author content terms,
        # verify that at least one non-author content term matches the chunk.
        # Matching solely author names in metadata without topical content is NOT evidence.
        author_tokens = [t for t in meaningful_tokens if t in KNOWN_CORPUS_AUTHORS]
        non_author_tokens = [t for t in meaningful_tokens if t not in KNOWN_CORPUS_AUTHORS]
        if author_tokens and non_author_tokens:
            non_author_matches = sum(1 for t in non_author_tokens if t in content_corpus)
            if non_author_matches == 0:
                return 0.0

        matches = sum(1 for t in meaningful_tokens if t in content_corpus)
        return matches / len(meaningful_tokens)

    def _evaluate_chunk_support(self, query: str, chunk: KnowledgeChunk) -> float:
        """Computes true passage support, distinguishing dense similarity from lexical matching.

        Prevents weak lexical matches and background vector similarity from falsely
        qualifying as strong or partial evidence.
        """
        meta = chunk.metadata
        dense_s = meta.get("dense_score", meta.get("similarity_score"))
        bm25_s = meta.get("bm25_score")

        # Fallback explicit score for unit test fixtures without retrieval models
        if "score" in meta and dense_s is None and bm25_s is None:
            return round(float(meta["score"]), 4)

        cov = self._compute_term_coverage(query, chunk)

        # 0. If zero non-stopword query terms match the passage, the passage
        # CANNOT support the query regardless of background vector similarity.
        # This prevents dense embedding background noise (~0.25-0.45) from masquerading as evidence.
        if cov == 0.0:
            return 0.0

        # 1. Both dense and BM25 available (hybrid agreement)
        if dense_s is not None and bm25_s is not None:
            dense_val = float(dense_s)
            if cov >= 0.50:
                return round(max(dense_val, 0.70 * dense_val + 0.30 * cov), 4)
            elif cov < 0.20:
                # Weak lexical overlap: if dense is not exceptionally high (>=0.75), discard as noise
                if dense_val < 0.75:
                    return 0.10
                return round(dense_val * 0.70, 4)
            return round(dense_val, 4)

        # 2. Pure dense vector match
        elif dense_s is not None:
            dense_val = float(dense_s)
            if cov < 0.20:
                if dense_val < 0.75:
                    return 0.10
                return round(dense_val * 0.70, 4)
            return round(dense_val, 4)

        # 3. Pure BM25 sparse match (lexical only)
        elif bm25_s is not None:
            bm25_val = float(bm25_s)
            # A weak lexical match (only matching 1 keyword out of several) is NOT sufficient
            if cov < 0.35:
                return 0.15  # Below partial threshold -> classified as NONE
            elif cov < 0.70:
                # Moderate coverage -> classified as PARTIAL
                return round(min(0.55, 0.25 + 0.35 * cov), 4)
            else:
                # High term coverage (>=70% of query keywords) with strong BM25 signal
                return round(min(0.90, 0.50 + 0.40 * cov), 4)

        # 4. Fallback explicit score (e.g. from unit test mock)
        elif "score" in meta:
            return round(float(meta["score"]), 4)

        return 0.0

    def assess(
        self,
        query: str,
        intent: IntentType,
        chunks: list[KnowledgeChunk],
        operational_error: Optional[str] = None,
    ) -> EvidenceAssessment:
        """Assess the quality and coverage of retrieved evidence.

        Args:
            query: User's inquiry text.
            intent: Classified intent type.
            chunks: Retrieved KnowledgeChunk instances.
            operational_error: Non-empty if retrieval encountered a system exception.

        Returns:
            EvidenceAssessment containing categorical sufficiency and rationale.
        """
        # 1. Operational error takes precedence
        if operational_error:
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.NONE,
                chunks=[],
                top_score=0.0,
                relevance_scores=[],
                reason=f"Retrieval could not be completed due to an operational error: {operational_error}",
                operational_error=operational_error,
            )

        # 2. Out of scope queries do not require evolutionary computation evidence
        if intent == IntentType.OUT_OF_SCOPE:
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.NONE,
                chunks=[],
                top_score=0.0,
                relevance_scores=[],
                reason="Query is outside the scope of Evolutionary Computation.",
            )

        # 3. Empty chunks list
        if not chunks:
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.NONE,
                chunks=[],
                top_score=0.0,
                relevance_scores=[],
                reason="No relevant knowledge chunks found in the knowledge base.",
            )

        # 4. Filter empty/too-short content
        valid_chunks: list[KnowledgeChunk] = [
            c for c in chunks if len(c.content.strip()) >= self.min_content_length
        ]
        if not valid_chunks:
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.NONE,
                chunks=[],
                top_score=0.0,
                relevance_scores=[],
                reason="Retrieved chunks contain insufficient substantive content.",
            )

        # Evaluate true passage support across valid chunks
        scores: list[float] = [self._evaluate_chunk_support(query, c) for c in valid_chunks]
        top_score = max(scores) if scores else 0.0

        # 5. Evaluate thresholds
        if top_score >= self.strong_threshold:
            strong_chunks = [
                c
                for c, s in zip(valid_chunks, scores)
                if s >= (self.strong_threshold * 0.8)
            ]
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.STRONG,
                chunks=strong_chunks or valid_chunks[:1],
                top_score=top_score,
                relevance_scores=scores,
                reason=(
                    f"Strong evidence retrieved (top score: {top_score:.4f} >= {self.strong_threshold:.4f}) "
                    f"matching {len(strong_chunks)} section(s)."
                ),
            )
        elif top_score >= self.partial_threshold:
            partial_chunks = [
                c
                for c, s in zip(valid_chunks, scores)
                if s >= self.partial_threshold
            ]
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.PARTIAL,
                chunks=partial_chunks or valid_chunks[:1],
                top_score=top_score,
                relevance_scores=scores,
                reason=(
                    f"Partial evidence retrieved (top score: {top_score:.4f} >= {self.partial_threshold:.4f}, "
                    f"below strong threshold {self.strong_threshold:.4f})."
                ),
            )
        else:
            return EvidenceAssessment(
                sufficiency=EvidenceSufficiency.NONE,
                chunks=[],
                top_score=top_score,
                relevance_scores=scores,
                reason=(
                    f"Retrieved passages fell below minimum relevance threshold "
                    f"(top score: {top_score:.4f} < {self.partial_threshold:.4f})."
                ),
            )
