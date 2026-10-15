"""Unit tests for Markdown chunking, frontmatter parsing, and structural preservation."""

import pytest
from app.knowledge.chunker import MarkdownChunker
from app.models.knowledge import KnowledgeChunk


def test_chunker_unsupported_file_extension(tmp_path) -> None:
    """Ensure non-markdown files are rejected with a clear ValueError."""
    chunker = MarkdownChunker()
    invalid_file = tmp_path / "data.csv"
    invalid_file.write_text("col1,col2\n1,2", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        chunker.chunk_document(invalid_file)


def test_chunker_nonexistent_file(tmp_path) -> None:
    """Ensure non-existent file path raises FileNotFoundError."""
    chunker = MarkdownChunker()
    nonexistent = tmp_path / "does_not_exist.md"

    with pytest.raises(FileNotFoundError):
        chunker.chunk_document(nonexistent)


def test_chunker_frontmatter_extraction(tmp_path) -> None:
    """Ensure YAML frontmatter is parsed into metadata and source fields."""
    content = """---
title: "Custom GA Specification"
source_id: "custom_ga_spec"
author: "Test Author"
license: "MIT"
---

# Section One

First paragraph of text explaining the evolutionary algorithm.
"""
    file_path = tmp_path / "spec.md"
    file_path.write_text(content, encoding="utf-8")

    chunker = MarkdownChunker(target_chunk_size=500)
    chunks = chunker.chunk_document(file_path)

    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk.source_id == "custom_ga_spec"
    assert chunk.source_title == "Custom GA Specification"
    assert chunk.metadata.get("author") == "Test Author"
    assert chunk.metadata.get("license") == "MIT"
    assert chunk.chunk_id == "custom_ga_spec_0000"
    assert len(chunk.content_hash) == 64  # SHA-256


def test_chunker_preserves_code_blocks(tmp_path) -> None:
    """Verify that fenced code blocks are kept intact within chunks."""
    content = """# Algorithm Section

Introductory text before pseudocode.

```python
def crossover(p1, p2):
    point = random.randint(1, len(p1) - 1)
    return p1[:point] + p2[point:], p2[:point] + p1[point:]
```

Concluding remark after the algorithm code block.
"""
    file_path = tmp_path / "crossover.md"
    file_path.write_text(content, encoding="utf-8")

    chunker = MarkdownChunker(target_chunk_size=400)
    chunks = chunker.chunk_document(file_path)

    assert len(chunks) >= 1
    # Check that code block is intact in the content
    full_content = "\n".join(c.content for c in chunks)
    assert "def crossover(p1, p2):" in full_content
    assert "return p1[:point] + p2[point:]" in full_content


def test_chunker_preserves_equations(tmp_path) -> None:
    """Verify that mathematical LaTeX display equations are preserved."""
    content = """# Fitness Selection

The selection probability for an individual is given by:

$$p_i = \\frac{f(x_i)}{\\sum_{j=1}^{N} f(x_j)}$$

Where $N$ is the population size.
"""
    file_path = tmp_path / "selection.md"
    file_path.write_text(content, encoding="utf-8")

    chunker = MarkdownChunker(target_chunk_size=400)
    chunks = chunker.chunk_document(file_path)

    assert len(chunks) >= 1
    full_content = "\n".join(c.content for c in chunks)
    assert "$$p_i = \\frac{f(x_i)}{\\sum_{j=1}^{N} f(x_j)}$$" in full_content


def test_chunker_section_hierarchy_tracking(tmp_path) -> None:
    """Ensure section headers build a hierarchical section_path."""
    content = """# Main Header

Introductory overview.

## Sub-Topic A

Details for sub-topic A.

### Granular Detail 1

Specific mechanics under sub-topic A.
"""
    file_path = tmp_path / "hierarchy.md"
    file_path.write_text(content, encoding="utf-8")

    chunker = MarkdownChunker(target_chunk_size=50)
    chunks = chunker.chunk_document(file_path)

    assert len(chunks) >= 1
    section_paths = [c.section_path for c in chunks]
    assert any("Main Header" in sp for sp in section_paths)


def test_chunker_idempotent_hashes_and_ids(tmp_path) -> None:
    """Ensure repeated chunking of identical text produces identical IDs and hashes."""
    content = """# Idempotence Test

Static content describing selection operators and tournament mechanics.
"""
    file_path = tmp_path / "idempotent.md"
    file_path.write_text(content, encoding="utf-8")

    chunker = MarkdownChunker(target_chunk_size=300)
    run1 = chunker.chunk_document(file_path)
    run2 = chunker.chunk_document(file_path)

    assert len(run1) == len(run2)
    for c1, c2 in zip(run1, run2):
        assert c1.chunk_id == c2.chunk_id
        assert c1.content_hash == c2.content_hash
        assert c1.content == c2.content
