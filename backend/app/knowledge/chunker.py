"""Section-aware Markdown chunker for Evolutionary Algorithm literature.

Parses hierarchical Markdown documents while preserving algorithmic pseudocode,
fenced code blocks, mathematical equations, and list items intact.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
from typing import Any, Optional
import yaml

from app.core.exceptions import KnowledgeError
from app.models.knowledge import KnowledgeChunk


class BaseChunker(ABC):
    """Abstract interface for document chunkers."""

    @abstractmethod
    def chunk_document(self, file_path: str | Path) -> list[KnowledgeChunk]:
        """Parse a document into structured KnowledgeChunk records."""
        raise NotImplementedError

    @abstractmethod
    def chunk_text(
        self,
        text: str,
        source_id: str = "document",
        source_title: str = "",
        metadata: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Split raw text into structured KnowledgeChunk records."""
        raise NotImplementedError


PAGE_PATTERN = re.compile(r"<!--\s*Page\s+(\d+)(?:\s*\(PDF\s*(\d+)\))?\s*-->", re.IGNORECASE)


@dataclass
class TextBlock:
    """An atomic block of parsed markdown text."""
    block_type: str  # 'heading', 'code', 'math', 'paragraph', 'list', 'page_marker'
    content: str
    heading_level: int = 0
    section_path: list[str] = None
    printed_page: Optional[int] = None
    pdf_page: Optional[int] = None


class MarkdownChunker(BaseChunker):
    """Hierarchical, section-aware chunker tailored for scientific & algorithmic markdown."""

    SUPPORTED_EXTENSIONS = {".md", ".markdown"}

    def __init__(
        self,
        target_chunk_chars: int = 1600,  # ~400 tokens (1 token ≈ 4 chars)
        overlap_chars: int = 240,       # ~60 tokens
        min_chunk_chars: int = 150,
        target_chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> None:
        if target_chunk_size is not None:
            target_chunk_chars = target_chunk_size * 4
        if chunk_overlap is not None:
            overlap_chars = chunk_overlap * 4
        self.target_chunk_chars = target_chunk_chars
        self.overlap_chars = overlap_chars
        self.min_chunk_chars = min_chunk_chars

    def parse_frontmatter(self, raw_text: str) -> tuple[dict[str, Any], str]:
        """Extract YAML frontmatter if present at the top of the file."""
        frontmatter_pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
        match = frontmatter_pattern.match(raw_text)
        if match:
            fm_text = match.group(1)
            try:
                metadata = yaml.safe_load(fm_text) or {}
                remaining_text = raw_text[match.end():]
                return metadata, remaining_text
            except Exception:
                return {}, raw_text
        return {}, raw_text

    def _split_into_blocks(
        self,
        text: str,
        initial_printed_page: Optional[int] = None,
        initial_pdf_page: Optional[int] = None,
    ) -> list[TextBlock]:
        """Tokenizes markdown text into atomic blocks preserving code, math, and page markers."""
        lines = text.splitlines(keepends=True)
        blocks: list[TextBlock] = []
        current_section_path: list[str] = []
        current_printed_page = initial_printed_page
        current_pdf_page = initial_pdf_page

        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]
            stripped = line.strip()

            # Empty lines
            if not stripped:
                i += 1
                continue

            # Page boundary comment: <!-- Page 13 (PDF 45) --> or <!-- Page 39 -->
            page_match = PAGE_PATTERN.search(stripped)
            if page_match:
                current_printed_page = int(page_match.group(1))
                current_pdf_page = (
                    int(page_match.group(2))
                    if page_match.group(2)
                    else current_printed_page
                )
                if stripped.startswith("<!--") and stripped.endswith("-->"):
                    blocks.append(
                        TextBlock(
                            block_type="page_marker",
                            content=stripped,
                            section_path=list(current_section_path),
                            printed_page=current_printed_page,
                            pdf_page=current_pdf_page,
                        )
                    )
                    i += 1
                    continue

            # Fenced code block: ``` ... ```
            if stripped.startswith("```"):
                fence = stripped[:3]
                code_lines = [line]
                i += 1
                while i < n:
                    code_lines.append(lines[i])
                    if lines[i].strip().startswith(fence):
                        i += 1
                        break
                    i += 1
                blocks.append(
                    TextBlock(
                        block_type="code",
                        content="".join(code_lines).strip(),
                        section_path=list(current_section_path),
                        printed_page=current_printed_page,
                        pdf_page=current_pdf_page,
                    )
                )
                continue

            # Display math block: $$ ... $$
            if stripped.startswith("$$"):
                math_lines = [line]
                i += 1
                while i < n:
                    math_lines.append(lines[i])
                    if "$$" in lines[i]:
                        i += 1
                        break
                    i += 1
                blocks.append(
                    TextBlock(
                        block_type="math",
                        content="".join(math_lines).strip(),
                        section_path=list(current_section_path),
                        printed_page=current_printed_page,
                        pdf_page=current_pdf_page,
                    )
                )
                continue

            # Headings: #, ##, ###, etc.
            heading_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
            if heading_match:
                level = len(heading_match.group(1))
                title = heading_match.group(2).strip()

                # Adjust section hierarchy path
                if level <= len(current_section_path):
                    current_section_path = current_section_path[:level - 1]
                current_section_path.append(title)

                blocks.append(
                    TextBlock(
                        block_type="heading",
                        content=stripped,
                        heading_level=level,
                        section_path=list(current_section_path),
                        printed_page=current_printed_page,
                        pdf_page=current_pdf_page,
                    )
                )
                i += 1
                continue

            # Regular paragraph or list
            para_lines = [line]
            i += 1
            while i < n:
                next_line = lines[i]
                next_stripped = next_line.strip()
                if (
                    not next_stripped
                    or next_stripped.startswith("#")
                    or next_stripped.startswith("```")
                    or next_stripped.startswith("$$")
                    or PAGE_PATTERN.search(next_stripped)
                ):
                    break
                para_lines.append(next_line)
                i += 1

            para_content = "".join(para_lines).strip()
            if para_content:
                blocks.append(
                    TextBlock(
                        block_type="paragraph",
                        content=para_content,
                        section_path=list(current_section_path),
                        printed_page=current_printed_page,
                        pdf_page=current_pdf_page,
                    )
                )

        return blocks

    def chunk_document(
        self,
        target: Path | str,
        source_id: Optional[str] = None,
        source_title: str = "",
        extra_metadata: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Convert a markdown file or raw text into a sequence of structured KnowledgeChunk objects.

        If target is a Path or a path-like string, it is read from disk with format validation.
        Otherwise, target is processed directly as raw markdown text.
        """
        path = Path(target) if isinstance(target, (Path, str)) else None
        is_path_like = (
            isinstance(target, Path)
            or (
                isinstance(target, str)
                and "\n" not in target
                and (path.suffix != "" or path.exists() or "/" in target or "\\" in target)
            )
        )

        if is_path_like and path is not None:
            if not path.exists():
                raise FileNotFoundError(f"Knowledge file not found at: {path}")

            if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                raise ValueError(
                    f"Unsupported file format '{path.suffix}'. "
                    f"Only Markdown documents {self.SUPPORTED_EXTENSIONS} are currently supported."
                )

            raw_text = path.read_text(encoding="utf-8")
            sid = source_id or path.stem
            stitle = source_title or sid.replace("_", " ").title()
            meta = {
                "file_path": str(path.resolve()),
                "file_name": path.name,
                **(extra_metadata or {}),
            }
            return self._chunk_content(
                content=raw_text,
                source_id=sid,
                source_title=stitle,
                extra_metadata=meta,
            )

        return self._chunk_content(
            content=str(target),
            source_id=source_id or "document",
            source_title=source_title,
            extra_metadata=extra_metadata,
        )

    def chunk_text(
        self,
        text: str,
        source_id: str = "document",
        source_title: str = "",
        metadata: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Split raw text into structured KnowledgeChunk records."""
        return self._chunk_content(
            content=text,
            source_id=source_id,
            source_title=source_title,
            extra_metadata=metadata,
        )

    def chunk_file(
        self,
        file_path: Path | str,
        source_id: Optional[str] = None,
    ) -> list[KnowledgeChunk]:
        """Read and chunk a markdown file from disk, enforcing supported file extensions."""
        return self.chunk_document(file_path, source_id=source_id)

    def _chunk_content(
        self,
        content: str,
        source_id: str,
        source_title: str = "",
        extra_metadata: Optional[dict[str, Any]] = None,
    ) -> list[KnowledgeChunk]:
        """Internal helper to convert markdown text into structured KnowledgeChunks."""
        frontmatter, clean_text = self.parse_frontmatter(content)
        metadata = {**(extra_metadata or {}), **frontmatter}

        # Override source_id / title if defined in frontmatter
        sid = metadata.get("source_id") or source_id
        title = metadata.get("title") or source_title or sid
        init_printed = metadata.get("page_start")
        init_pdf = metadata.get("pdf_page_start", init_printed)
        blocks = self._split_into_blocks(clean_text, initial_printed_page=init_printed, initial_pdf_page=init_pdf)

        chunks: list[KnowledgeChunk] = []
        current_chunk_blocks: list[TextBlock] = []
        current_char_count = 0
        chunk_idx = 0

        def flush_chunk(blocks_to_flush: list[TextBlock]) -> None:
            nonlocal chunk_idx
            if not blocks_to_flush:
                return

            # Combine content
            section_path = blocks_to_flush[0].section_path if blocks_to_flush else []
            combined_body = "\n\n".join(b.content for b in blocks_to_flush).strip()
            if not combined_body:
                return

            # Context prefix if not already present
            header_prefix = ""
            if section_path:
                header_prefix = f"# {' > '.join(section_path)}\n\n"

            final_content = (header_prefix + combined_body).strip()
            content_hash = hashlib.sha256(final_content.encode("utf-8")).hexdigest()
            chunk_id = f"{sid}_{chunk_idx:04d}"

            # Calculate accurate page provenance from blocks
            printed_pages = [b.printed_page for b in blocks_to_flush if b.printed_page is not None]
            pdf_pages = [b.pdf_page for b in blocks_to_flush if b.pdf_page is not None]

            p_start_printed = min(printed_pages) if printed_pages else metadata.get("page_start_printed", metadata.get("page_start"))
            p_end_printed = max(printed_pages) if printed_pages else metadata.get("page_end_printed", metadata.get("page_end", p_start_printed))

            p_start_pdf = min(pdf_pages) if pdf_pages else metadata.get("page_start_pdf", metadata.get("pdf_page_start", p_start_printed))
            p_end_pdf = max(pdf_pages) if pdf_pages else metadata.get("page_end_pdf", metadata.get("pdf_page_end", p_end_printed))

            page_label = ""
            if p_start_printed is not None and p_start_pdf is not None and p_start_printed != p_start_pdf:
                pr_part = f"pp. {p_start_printed}-{p_end_printed}" if (p_end_printed is not None and p_end_printed != p_start_printed) else f"p. {p_start_printed}"
                pdf_part = f"PDF pp. {p_start_pdf}-{p_end_pdf}" if (p_end_pdf is not None and p_end_pdf != p_start_pdf) else f"PDF p. {p_start_pdf}"
                page_label = f"{pr_part} ({pdf_part})"
            elif p_start_printed is not None:
                page_label = f"pp. {p_start_printed}-{p_end_printed}" if (p_end_printed is not None and p_end_printed != p_start_printed) else f"p. {p_start_printed}"
            elif p_start_pdf is not None:
                page_label = f"PDF pp. {p_start_pdf}-{p_end_pdf}" if (p_end_pdf is not None and p_end_pdf != p_start_pdf) else f"PDF p. {p_start_pdf}"

            chunk_meta = {
                **metadata,
                "section": " > ".join(section_path),
                "source_title": title,
                "chunk_index": chunk_idx,
                "has_code": any(b.block_type == "code" for b in blocks_to_flush),
                "has_math": any(b.block_type == "math" for b in blocks_to_flush),
                "page_start_printed": p_start_printed,
                "page_end_printed": p_end_printed,
                "page_start_pdf": p_start_pdf,
                "page_end_pdf": p_end_pdf,
                "printed_page": p_start_printed,
                "pdf_page": p_start_pdf,
                "page_start": p_start_printed,
                "page_end": p_end_printed,
                "page_label": page_label,
            }

            chunks.append(
                KnowledgeChunk(
                    chunk_id=chunk_id,
                    source_id=sid,
                    source_title=title,
                    topic=metadata.get("topic", "evolutionary_computation"),
                    section_path=section_path,
                    content=final_content,
                    chunk_index=chunk_idx,
                    content_hash=content_hash,
                    metadata=chunk_meta,
                )
            )
            chunk_idx += 1

        for b in blocks:
            # Skip standalone headings that will be included in the section prefix
            if b.block_type == "heading":
                continue

            block_len = len(b.content)

            # If adding this block exceeds target size and we already have content
            if current_char_count + block_len > self.target_chunk_chars and current_chunk_blocks:
                flush_chunk(current_chunk_blocks)

                # Compute overlap from end of current chunk
                overlap_blocks: list[TextBlock] = []
                overlap_chars_accum = 0
                for rev_block in reversed(current_chunk_blocks):
                    if overlap_chars_accum + len(rev_block.content) <= self.overlap_chars:
                        overlap_blocks.insert(0, rev_block)
                        overlap_chars_accum += len(rev_block.content)
                    else:
                        break

                current_chunk_blocks = overlap_blocks + [b]
                current_char_count = sum(len(x.content) for x in current_chunk_blocks)
            else:
                current_chunk_blocks.append(b)
                current_char_count += block_len

        # Flush any remaining content
        if current_chunk_blocks:
            flush_chunk(current_chunk_blocks)

        return chunks
