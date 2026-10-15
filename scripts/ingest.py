"""Knowledge Ingestion CLI script.

Ingests Markdown documents from the knowledge_base directory, extracts metadata,
splits into semantically sound chunks preserving code and equations, generates
embeddings, and indexes them into the persistent ChromaDB knowledge store.

Usage:
    python scripts/ingest.py
    python scripts/ingest.py --source-dir knowledge_base --provider mock
    python scripts/ingest.py --force-reload
"""

import argparse
from pathlib import Path
import sys

# Ensure backend modules are on sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.core.config import settings
from app.knowledge.bm25 import BM25Index
from app.knowledge.chunker import MarkdownChunker
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.source_manager import SourceManager
from app.llm.provider import LLMProviderFactory
from app.models.knowledge import KnowledgeSource, SourceType


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ingest Evolutionary Computation knowledge assets into ChromaDB."
    )
    parser.add_argument(
        "--source-dir",
        type=str,
        default=settings.knowledge.base_dir,
        help="Path to directory containing markdown documents to ingest.",
    )
    parser.add_argument(
        "--persist-dir",
        type=str,
        default=settings.knowledge.persist_dir,
        help="Path to persistent ChromaDB storage directory.",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=settings.knowledge.collection_name,
        help="ChromaDB collection name.",
    )
    parser.add_argument(
        "--provider",
        type=str,
        default=settings.knowledge.embedding_provider,
        choices=["local", "mock", "sentence-transformers", "placeholder"],
        help="Embedding provider ('local' for sentence-transformers, 'mock' for CPU unit vectors).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=settings.knowledge.embedding_model,
        help="Embedding model name.",
    )
    parser.add_argument(
        "--dimension",
        type=int,
        default=settings.knowledge.embedding_dimension,
        help="Embedding vector dimension.",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=settings.knowledge.chunk_size_tokens,
        help="Target chunk size in tokens.",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=settings.knowledge.chunk_overlap_tokens,
        help="Overlap between consecutive chunks in tokens.",
    )
    parser.add_argument(
        "--force-reload",
        action="store_true",
        help="Force re-indexing even if document content hash has not changed.",
    )
    parser.add_argument(
        "--bm25-path",
        type=str,
        default=settings.knowledge.bm25_persist_path,
        help="Path to persistent BM25 sparse index JSON file.",
    )
    parser.add_argument(
        "--rebuild-bm25",
        action="store_true",
        help="Rebuild BM25 index from all currently indexed ChromaDB chunks and exit.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    source_dir = Path(args.source_dir)
    if not source_dir.is_absolute():
        source_dir = REPO_ROOT / source_dir

    persist_dir = Path(args.persist_dir)
    if not persist_dir.is_absolute():
        persist_dir = REPO_ROOT / persist_dir

    bm25_path = Path(args.bm25_path)
    if not bm25_path.is_absolute():
        bm25_path = REPO_ROOT / bm25_path

    print("==================================================")
    print("      EvoAcademy Knowledge Ingestion Pipeline     ")
    print("==================================================")
    print(f"Source Directory:    {source_dir}")
    print(f"Persistence Path:    {persist_dir}")
    print(f"BM25 Index Path:     {bm25_path}")
    print(f"Collection Name:     {args.collection}")
    print(f"Embedding Provider:  {args.provider} ({args.model}, dim={args.dimension})")
    print(f"Chunk Sizing:        {args.chunk_size} tokens (overlap: {args.chunk_overlap})")
    print("--------------------------------------------------")

    store = KnowledgeStore(
        persist_dir=str(persist_dir),
        collection_name=args.collection,
    )

    # Handle explicit --rebuild-bm25 request
    if args.rebuild_bm25:
        print("\nRebuilding BM25 sparse index directly from indexed ChromaDB chunks...")
        all_chunks = store.get_all_chunks()
        if not all_chunks:
            print("ChromaDB collection contains 0 chunks. Cannot rebuild BM25 index.", file=sys.stderr)
            return 1
        bm25_index = BM25Index()
        bm25_index.add_chunks(all_chunks)
        bm25_index.save(bm25_path)
        print(f"Successfully rebuilt BM25 index with {len(all_chunks)} chunks -> {bm25_path}")
        return 0

    if not source_dir.exists():
        print(f"Error: Source directory '{source_dir}' does not exist.", file=sys.stderr)
        return 1

    # Discover Markdown files
    if source_dir.is_file():
        if source_dir.suffix.lower() not in {".md", ".markdown"}:
            print(f"Error: Unsupported file format '{source_dir.suffix}'. Only Markdown files (.md) are supported.", file=sys.stderr)
            return 1
        md_files = [source_dir]
    else:
        md_files = sorted(list(source_dir.rglob("*.md")))

    total_discovered = len(md_files)
    print(f"Discovered {total_discovered} Markdown document(s).")

    if total_discovered == 0:
        print("No documents found to process. Exiting.")
        return 0

    chunker = MarkdownChunker(
        target_chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )

    source_mgr = SourceManager()

    provider = LLMProviderFactory.create_embedding_provider(
        provider_name=args.provider,
        model_name=args.model,
        dimension=args.dimension,
    )

    # Load or initialize BM25 index
    bm25_index = BM25Index.load(bm25_path) if bm25_path.exists() and not args.force_reload else BM25Index()

    processed_docs = 0
    skipped_docs = 0
    chunks_created = 0
    chunks_skipped = 0
    embeddings_generated = 0
    errors: list[str] = []
    warnings: list[str] = []

    for file_path in md_files:
        rel_path = file_path.relative_to(REPO_ROOT) if file_path.is_relative_to(REPO_ROOT) else file_path
        print(f"\nProcessing: {rel_path}")

        try:
            chunks = chunker.chunk_document(file_path)
            if not chunks:
                warnings.append(f"Document produced 0 chunks: {rel_path}")
                continue

            source_id = chunks[0].source_id
            source_title = chunks[0].source_title

            # Check existing chunks in store for idempotence
            existing_chunks = store.get_chunks_by_source(source_id)
            existing_hashes = {c.chunk_id: c.content_hash for c in existing_chunks}
            new_hashes = {c.chunk_id: c.content_hash for c in chunks}

            # If not force-reload and hashes match identically, skip
            if not args.force_reload and existing_hashes and existing_hashes == new_hashes:
                print(f"  -> Content unchanged (source_id: {source_id}). Skipping {len(chunks)} chunk(s).")
                skipped_docs += 1
                chunks_skipped += len(chunks)
                continue

            # If document content changed, purge old chunks first to avoid orphaned chunks
            if existing_chunks:
                store.delete_by_source(source_id)
                bm25_index.delete_by_source(source_id)

            # Generate embeddings for new chunks
            contents = [c.content for c in chunks]
            vectors = provider.embed_batch(contents)
            embeddings_generated += len(vectors)

            # Assign embeddings to chunks and index in ChromaDB
            for idx, vec in enumerate(vectors):
                chunks[idx].embedding = vec

            indexed_ids = store.add_chunks(chunks, embeddings=vectors)

            # Also index into BM25 index
            try:
                bm25_index.add_chunks(chunks)
            except Exception as b_exc:
                err_msg = f"BM25 sparse indexing failed for {rel_path}: {b_exc}"
                print(f"  -> ERROR (BM25): {err_msg}", file=sys.stderr)
                errors.append(err_msg)

            chunks_created += len(indexed_ids)
            processed_docs += 1

            # Register source metadata
            first_meta = chunks[0].metadata
            raw_st = str(first_meta.get("source_type", "")).lower()
            if "textbook" in raw_st:
                source_type = SourceType.TEXTBOOK
            elif "paper" in raw_st or "conference" in raw_st:
                source_type = SourceType.RESEARCH_PAPER
            else:
                source_type = SourceType.DOCUMENTATION

            authors_val = first_meta.get("authors", ["EvoAcademy Team"])
            if isinstance(authors_val, str):
                authors_val = [authors_val]

            source_mgr.register_source(
                KnowledgeSource(
                    source_id=source_id,
                    title=source_title,
                    source_type=source_type,
                    authors=authors_val,
                    author=authors_val[0] if authors_val else "EvoAcademy Team",
                    publication_year=first_meta.get("publication_year"),
                    publisher_or_journal=first_meta.get("publisher") or first_meta.get("conference"),
                    provenance=str(rel_path),
                    metadata=first_meta,
                )
            )

            print(f"  -> Successfully indexed {len(indexed_ids)} chunk(s) (source_id: {source_id}).")

        except Exception as exc:
            err_msg = f"Failed processing {rel_path}: {exc}"
            print(f"  -> ERROR: {err_msg}", file=sys.stderr)
            errors.append(err_msg)

    # Persist updated BM25 index to disk
    if processed_docs > 0 or not bm25_path.exists():
        try:
            bm25_index.save(bm25_path)
            print(f"\nSaved synchronized BM25 sparse index to: {bm25_path}")
        except Exception as save_exc:
            err_msg = f"Failed saving BM25 index to {bm25_path}: {save_exc}"
            print(f"ERROR: {err_msg}", file=sys.stderr)
            errors.append(err_msg)

    print("\n==================================================")
    print("              Ingestion Summary Report            ")
    print("==================================================")
    print(f"Documents Discovered:    {total_discovered}")
    print(f"Documents Processed:     {processed_docs}")
    print(f"Documents Skipped:       {skipped_docs}")
    print(f"Chunks Created/Updated:  {chunks_created}")
    print(f"Chunks Skipped:          {chunks_skipped}")
    print(f"Embeddings Generated:    {embeddings_generated}")
    print(f"Total Stored in Dense:   {store.count()} chunks")
    print(f"Total Stored in BM25:    {bm25_index.doc_count} chunks")
    print(f"Warnings:                {len(warnings)}")
    print(f"Errors:                  {len(errors)}")

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print("\nErrors:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nIngestion completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
