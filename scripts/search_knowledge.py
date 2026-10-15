"""Retrieval smoke-test CLI script.

Accepts a natural-language query and retrieves the top-ranked knowledge chunks
from the persistent ChromaDB store, printing source metadata, section hierarchy,
similarity score, and grounded text passages.

Usage:
    python scripts/search_knowledge.py "How does Differential Evolution generate trial vectors?"
    python scripts/search_knowledge.py "What is the 1/5th success rule in Evolution Strategies?" --top-k 3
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
from app.knowledge.knowledge_store import KnowledgeStore
from app.knowledge.retriever import KnowledgeRetriever
from app.llm.provider import LLMProviderFactory


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query the indexed Evolutionary Computation knowledge base."
    )
    parser.add_argument(
        "query",
        type=str,
        help="Natural-language question or query string.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of top passages to return (default: 3).",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.0,
        help="Minimum similarity score threshold (default: 0.0).",
    )
    parser.add_argument(
        "--persist-dir",
        type=str,
        default=settings.knowledge.persist_dir,
        help="Path to ChromaDB persistence directory.",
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
        choices=["local", "mock", "sentence-transformers"],
        help="Embedding provider ('local' or 'mock').",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="hybrid",
        choices=["hybrid", "dense", "bm25"],
        help="Retrieval mode: 'hybrid' (RRF dense + BM25), 'dense', or 'bm25' (default: hybrid).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    persist_dir = Path(args.persist_dir)
    if not persist_dir.is_absolute():
        persist_dir = REPO_ROOT / persist_dir

    if not persist_dir.exists():
        print(
            f"Error: Persistence directory '{persist_dir}' does not exist.\n"
            "Please run 'python scripts/ingest.py' first to build the knowledge index.",
            file=sys.stderr,
        )
        return 1

    store = KnowledgeStore(
        persist_dir=str(persist_dir),
        collection_name=args.collection,
    )

    if store.count() == 0:
        print(
            f"Warning: Collection '{args.collection}' is currently empty (0 chunks).\n"
            "Please run 'python scripts/ingest.py' first to populate the knowledge base.",
            file=sys.stderr,
        )
        return 1

    provider = LLMProviderFactory.create_embedding_provider(
        provider_name=args.provider,
        model_name=settings.knowledge.embedding_model,
        dimension=settings.knowledge.embedding_dimension,
    )

    retriever = KnowledgeRetriever(
        knowledge_store=store,
        embedding_provider=provider,
        retrieval_mode=args.mode,
        top_k=args.top_k,
        min_score=args.min_score,
    )

    print("==================================================")
    print("      EvoAcademy Knowledge Retrieval Search       ")
    print("==================================================")
    print(f"Query:     \"{args.query}\"")
    print(f"Mode:      {args.mode.upper()}")
    print(f"Top-K:     {args.top_k}")
    print(f"Min Score: {args.min_score}")
    print(f"Provider:  {args.provider}")
    print("--------------------------------------------------\n")

    results = retriever.retrieve(args.query, top_k=args.top_k)

    if not results:
        print("No matching knowledge chunks found for this query.")
        return 0

    print(f"Found {len(results)} relevant knowledge chunk(s):\n")

    for rank, chunk in enumerate(results, start=1):
        score = chunk.metadata.get("similarity_score", "N/A")
        rrf_s = chunk.metadata.get("rrf_score", "N/A")
        bm25_s = chunk.metadata.get("bm25_score", "N/A")
        dense_s = chunk.metadata.get("dense_score", "N/A")
        dense_r = chunk.metadata.get("dense_rank", "N/A")
        bm25_r = chunk.metadata.get("bm25_rank", "N/A")

        print(f"[{rank}] Chunk ID:      {chunk.chunk_id}")
        print(f"    Source Title:  {chunk.source_title}")
        print(f"    Source ID:     {chunk.source_id}")
        sec_str = " > ".join(chunk.section_path) if isinstance(chunk.section_path, list) else str(chunk.section_path or "Root")
        print(f"    Section:       {sec_str}")
        if args.mode == "hybrid":
            print(f"    Hybrid RRF:    Score: {rrf_s} (Dense Rank: {dense_r}, BM25 Rank: {bm25_r})")
        elif args.mode == "bm25":
            print(f"    BM25 Score:    {bm25_s} (BM25 Rank: {bm25_r})")
        else:
            print(f"    Dense Score:   {dense_s} (Dense Rank: {dense_r})")
        print("    ----------------------------------------------")
        # Indent content slightly
        lines = chunk.content.strip().split("\n")
        preview = "\n".join(f"    | {line}" for line in lines)
        print(preview)
        print("    ----------------------------------------------\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
