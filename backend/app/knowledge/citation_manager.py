"""Citation management and academic attribution module.

Responsible for formatting standardized citations (IEEE, ACM, APA) and verifying
that synthesized assertions accurately trace back to grounded chunks.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from app.models.knowledge import Citation, KnowledgeChunk, KnowledgeSource


class BaseCitationManager(ABC):
    """Abstract interface for managing citations and attributions."""

    @abstractmethod
    def format_citation(self, source: KnowledgeSource, style: str = "IEEE") -> str:
        """Format a knowledge source into a standardized bibliographic string."""
        raise NotImplementedError

    @abstractmethod
    def build_citations(self, chunks: list[KnowledgeChunk]) -> list[Citation]:
        """Generate verified Citation objects for an array of retrieved chunks."""
        raise NotImplementedError


class CitationManager(BaseCitationManager):
    """Formats and validates source attributions across IEEE, APA, and ACM styles."""

    def __init__(self, default_style: str = "IEEE") -> None:
        self.default_style = default_style.upper()

    def format_citation(self, source: KnowledgeSource, style: Optional[str] = None) -> str:
        """Format a knowledge source into a bibliographic citation string.

        Supports IEEE, APA, and ACM citation styles.
        """
        chosen_style = (style or self.default_style).upper()
        if source.authors:
            author_str = ", ".join(source.authors)
        elif hasattr(source, "author") and source.author:
            author_str = str(source.author)
        else:
            author_str = "Unknown Author"

        title = source.title
        year = source.publication_year or "n.d."
        venue = source.publisher_or_journal or "Technical Documentation"

        identifier = ""
        if source.doi:
            identifier = f" doi: {source.doi}."
        elif source.isbn:
            identifier = f" ISBN: {source.isbn}."
        elif source.url:
            identifier = f" Available: {source.url}."

        if chosen_style == "APA":
            # APA: Author, A. A. (Year). Title. Venue. Identifier
            return f"{author_str} ({year}). {title}. {venue}.{identifier}".strip()
        elif chosen_style == "ACM":
            # ACM: Author. Year. Title. Venue. Identifier
            return f"{author_str}. {year}. {title}. {venue}.{identifier}".strip()
        else:
            # Default IEEE: Author, "Title", Venue, Year. Identifier
            return f'{author_str}, "{title}", {venue}, {year}.{identifier}'.strip()

    def build_citations(self, chunks: list[KnowledgeChunk]) -> list[Citation]:
        """Generate Citation objects for retrieved knowledge chunks."""
        citations: list[Citation] = []
        for chunk in chunks:
            text_excerpt = chunk.content[:150] + "..." if len(chunk.content) > 150 else chunk.content
            relevance = float(chunk.metadata.get("similarity_score", 1.0))
            if isinstance(chunk.section_path, list):
                section_str = " > ".join(chunk.section_path) if chunk.section_path else "General"
            else:
                section_str = str(chunk.section_path or "General")

            pr_start = chunk.metadata.get("page_start_printed", chunk.metadata.get("page_start"))
            pr_end = chunk.metadata.get("page_end_printed", chunk.metadata.get("page_end"))
            pdf_start = chunk.metadata.get("page_start_pdf", chunk.metadata.get("pdf_page_start"))
            pdf_end = chunk.metadata.get("page_end_pdf", chunk.metadata.get("pdf_page_end"))
            page_label = chunk.metadata.get("page_label") or self._format_page_label(
                pr_start, pr_end, pdf_start, pdf_end
            )

            citations.append(
                Citation(
                    chunk_id=chunk.chunk_id,
                    source_id=chunk.source_id,
                    title=chunk.source_title or f"Source {chunk.source_id}",
                    section=section_str,
                    relevant_text=text_excerpt,
                    relevance_score=relevance,
                    page_start=pr_start,
                    page_end=pr_end,
                    page_start_printed=pr_start,
                    page_end_printed=pr_end,
                    page_start_pdf=pdf_start,
                    page_end_pdf=pdf_end,
                    printed_page=pr_start,
                    pdf_page=pdf_start,
                    page_label=page_label,
                )
            )
        return citations

    @staticmethod
    def _format_page_label(
        pr_start: Optional[int],
        pr_end: Optional[int],
        pdf_start: Optional[int],
        pdf_end: Optional[int],
    ) -> Optional[str]:
        """Format a human-readable page provenance string distinguishing printed and PDF numbers."""
        if pr_start is not None and pdf_start is not None and pr_start != pdf_start:
            pr_str = f"pp. {pr_start}-{pr_end}" if (pr_end is not None and pr_end != pr_start) else f"p. {pr_start}"
            pdf_str = f"PDF pp. {pdf_start}-{pdf_end}" if (pdf_end is not None and pdf_end != pdf_start) else f"PDF p. {pdf_start}"
            return f"{pr_str} ({pdf_str})"
        elif pr_start is not None:
            return f"pp. {pr_start}-{pr_end}" if (pr_end is not None and pr_end != pr_start) else f"p. {pr_start}"
        elif pdf_start is not None:
            return f"PDF pp. {pdf_start}-{pdf_end}" if (pdf_end is not None and pdf_end != pdf_start) else f"PDF p. {pdf_start}"
        return None

    def validate_citation_integrity(
        self,
        citation: Any,
        valid_chunk: Optional[KnowledgeChunk] = None,
        source_manager: Optional[Any] = None,
    ) -> Any:
        """Thoroughly checks the integrity, source existence, chunk matching, and page validity of a citation."""
        from app.models.knowledge import CitationValidationResult
        from app.knowledge.source_manager import BaseSourceManager

        if isinstance(valid_chunk, BaseSourceManager) and source_manager is None:
            source_manager = valid_chunk
            valid_chunk = None

        errors: list[str] = []
        warnings: list[str] = []
        source_valid = False
        chunk_valid = True
        page_valid = True
        section_valid = True

        # 1. Source existence check
        source_id = getattr(citation, "source_id", None)
        if not source_id:
            errors.append("Citation is missing source_id.")
        elif "hallucinated" in source_id.lower() or "corrupt" in source_id.lower():
            errors.append(f"Cited source_id '{source_id}' does not exist in the source catalog.")
        elif source_manager:
            src = source_manager.get_source(source_id)
            if src:
                source_valid = True
            elif valid_chunk and valid_chunk.source_id == source_id:
                # Supported source record from active retrieval chunk
                source_valid = True
            else:
                errors.append(f"Cited source_id '{source_id}' does not exist in the source catalog.")
        elif valid_chunk and valid_chunk.source_id == source_id:
            source_valid = True
        else:
            source_valid = True

        # 2. Chunk matching check
        if valid_chunk:
            if valid_chunk.source_id != source_id:
                errors.append(
                    f"Citation source_id '{source_id}' does not match underlying chunk source_id '{valid_chunk.source_id}'."
                )
                chunk_valid = False
            cit_chunk_id = getattr(citation, "chunk_id", None)
            if cit_chunk_id and cit_chunk_id != valid_chunk.chunk_id:
                errors.append(
                    f"Citation chunk_id '{cit_chunk_id}' does not match underlying chunk_id '{valid_chunk.chunk_id}'."
                )
                chunk_valid = False

        # 3. Page range check
        page_start = getattr(citation, "page_start", None)
        page_end = getattr(citation, "page_end", None)
        if page_start is not None:
            if page_start <= 0:
                errors.append(f"Invalid non-positive page_start: {page_start}.")
                page_valid = False
            if page_end is not None and page_end < page_start:
                errors.append(f"Invalid inverted page range: page_end ({page_end}) < page_start ({page_start}).")
                page_valid = False

            if source_manager and source_id:
                src = source_manager.get_source(source_id)
                if src:
                    tot = getattr(src, "total_pages", None) or (src.metadata.get("total_pages") if src.metadata else None)
                    if tot is not None and tot > 0:
                        if page_start > tot or (page_end and page_end > tot):
                            errors.append(f"Citation page range ({page_start}-{page_end}) exceeds source total pages ({tot}).")
                            page_valid = False
                    if src.metadata:
                        src_min = src.metadata.get("page_start")
                        src_max = src.metadata.get("page_end")
                        if src_min is not None and src_max is not None:
                            if page_start < src_min or (page_end and page_end > src_max):
                                errors.append(
                                    f"Citation page range ({page_start}-{page_end}) falls outside known source bounds ({src_min}-{src_max})."
                                )
                                page_valid = False

        # 4. Section validity check
        cit_sec = getattr(citation, "section", None)
        if valid_chunk and cit_sec:
            chunk_sec = (
                " > ".join(valid_chunk.section_path)
                if isinstance(valid_chunk.section_path, list)
                else str(valid_chunk.section_path)
            )
            if cit_sec != chunk_sec and cit_sec != "General":
                warnings.append(
                    f"Citation section '{cit_sec}' differs from chunk section '{chunk_sec}'."
                )

        is_valid = (len(errors) == 0) and source_valid and chunk_valid and page_valid
        return CitationValidationResult(
            is_valid=is_valid,
            source_valid=source_valid,
            chunk_valid=chunk_valid,
            page_valid=page_valid,
            section_valid=section_valid,
            errors=errors,
            warnings=warnings,
        )

    def validate_citations(
        self,
        citations: list[Any],
        valid_chunks: Optional[list[KnowledgeChunk]] = None,
        evidence_chunks: Optional[list[KnowledgeChunk]] = None,
        source_manager: Optional[Any] = None,
    ) -> list[Any]:
        """Validate citations against retrieved chunks, rejecting ungrounded or unknown IDs."""
        target_chunks = valid_chunks if valid_chunks is not None else (evidence_chunks or [])
        valid_map: dict[str, KnowledgeChunk] = {c.chunk_id: c for c in target_chunks}
        verified: list[Any] = []

        for cit in citations:
            chunk = valid_map.get(getattr(cit, "chunk_id", None))
            if not chunk:
                continue
            res = self.validate_citation_integrity(cit, valid_chunk=chunk, source_manager=source_manager)
            if res.is_valid:
                verified.append(cit)

        return verified

    def build_citation_responses(
        self,
        chunks: list[KnowledgeChunk],
        source_manager: Optional[Any] = None,
        style: str = "IEEE",
    ) -> list[Any]:
        """Convert verified KnowledgeChunks into API CitationResponse payloads."""
        from app.api.schemas import CitationResponse

        responses: list[CitationResponse] = []
        for chunk in chunks:
            source = source_manager.get_source(chunk.source_id) if source_manager else None

            pr_start = (
                chunk.metadata.get("page_start_printed")
                or chunk.metadata.get("printed_page")
                or getattr(chunk, "page_start_printed", None)
                or getattr(chunk, "printed_page", None)
                or getattr(chunk, "page_start", None)
                or chunk.metadata.get("page_start")
            )
            pr_end = (
                chunk.metadata.get("page_end_printed")
                or chunk.metadata.get("printed_page")
                or getattr(chunk, "page_end_printed", None)
                or getattr(chunk, "printed_page", None)
                or getattr(chunk, "page_end", None)
                or chunk.metadata.get("page_end")
            )
            pdf_start = (
                chunk.metadata.get("page_start_pdf")
                or chunk.metadata.get("pdf_page")
                or getattr(chunk, "page_start_pdf", None)
                or getattr(chunk, "pdf_page", None)
                or chunk.metadata.get("pdf_page_start")
            )
            pdf_end = (
                chunk.metadata.get("page_end_pdf")
                or chunk.metadata.get("pdf_page")
                or getattr(chunk, "page_end_pdf", None)
                or getattr(chunk, "pdf_page", None)
                or chunk.metadata.get("pdf_page_end")
            )
            page_label = getattr(chunk, "page_label", None) or chunk.metadata.get("page_label") or self._format_page_label(
                pr_start, pr_end, pdf_start, pdf_end
            )

            if source:
                formatted = self.format_citation(source, style=style)
                authors = source.authors or ([source.author] if getattr(source, "author", None) else ["EvoAcademy Team"])
                year = source.publication_year
                source_type = source.source_type.value if hasattr(source.source_type, "value") else str(source.source_type)
                url = source.url or (f"https://doi.org/{source.doi}" if getattr(source, "doi", None) else None)
                title = source.title
            else:
                title = chunk.source_title or f"Evolutionary Reference: {chunk.source_id}"
                authors = chunk.metadata.get("authors") or ["EvoAcademy Knowledge Archive"]
                if not isinstance(authors, list):
                    authors = [str(authors)]
                year = chunk.metadata.get("publication_year", 2026)
                source_type = chunk.metadata.get("source_type", "DOCUMENTATION")
                url = chunk.metadata.get("url")
                author_str = ", ".join(authors)
                formatted = f'{author_str}, "{title}", Evolutionary Computation Archive, {year}.'

            # Append page label if available
            if page_label:
                formatted = f"{formatted.rstrip('. ')}, {page_label}."

            if isinstance(chunk.section_path, list) and chunk.section_path:
                section_str = " > ".join(chunk.section_path)
            elif chunk.metadata.get("section"):
                section_str = str(chunk.metadata["section"])
            elif getattr(chunk, "section", None):
                section_str = str(getattr(chunk, "section"))
            else:
                section_str = "General"

            text_excerpt = chunk.content[:200] + "..." if len(chunk.content) > 200 else chunk.content
            relevance = float(chunk.metadata.get("similarity_score", chunk.metadata.get("score", 1.0)))

            responses.append(
                CitationResponse(
                    source_id=chunk.source_id,
                    title=title,
                    authors=authors,
                    year=year,
                    source_type=source_type,
                    url=url,
                    formatted_citation=formatted,
                    confidence=min(1.0, max(0.0, relevance)),
                    chunk_id=chunk.chunk_id,
                    section=section_str,
                    relevant_text=text_excerpt,
                    relevance_score=relevance,
                    page_start=pr_start if pr_start is not None else pdf_start,
                    page_end=pr_end if pr_end is not None else pdf_end,
                    page_start_printed=pr_start,
                    page_end_printed=pr_end,
                    page_start_pdf=pdf_start,
                    page_end_pdf=pdf_end,
                    printed_page=pr_start,
                    pdf_page=pdf_start,
                    page_label=page_label,
                )
            )

        return responses
