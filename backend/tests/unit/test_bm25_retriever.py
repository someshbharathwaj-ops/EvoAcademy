"""Unit tests for BM25 sparse retriever and EC-aware tokenization (Phase 7)."""

import tempfile
from pathlib import Path
import pytest

from app.knowledge.bm25 import BM25Index, BM25Retriever, ECBM25Tokenizer
from app.models.knowledge import KnowledgeChunk


@pytest.fixture
def tokenizer() -> ECBM25Tokenizer:
    return ECBM25Tokenizer()


@pytest.fixture
def sample_ec_chunks() -> list[KnowledgeChunk]:
    return [
        KnowledgeChunk(
            chunk_id="chunk_nsga2",
            source_id="moo_deb_2002",
            source_title="NSGA-II Multi-Objective Optimization",
            content="NSGA-II uses fast non-dominated sorting and crowding distance to maintain diverse Pareto fronts.",
            section_path=["Algorithms", "NSGA-II"],
        ),
        KnowledgeChunk(
            chunk_id="chunk_cmaes",
            source_id="hansen_2001",
            source_title="CMA-ES Tutorial",
            content="CMA-ES adapts a covariance matrix for continuous ill-conditioned optimization problems.",
            section_path=["Algorithms", "CMA-ES"],
        ),
        KnowledgeChunk(
            chunk_id="chunk_es_one_plus_one",
            source_id="rechenberg_1973",
            source_title="Evolution Strategies",
            content="The (1+1)-ES modifies a single parent with Gaussian mutation and follows the 1/5th success rule.",
            section_path=["Algorithms", "(1+1)-ES"],
        ),
        KnowledgeChunk(
            chunk_id="chunk_operators",
            source_id="goldberg_1989",
            source_title="Genetic Algorithms in Search, Optimization, and Machine Learning",
            content="Crossover operators include Simulated Binary Crossover (SBX) and Partially Mapped Crossover (PMX) for permutations.",
            section_path=["Operators", "Recombination"],
        ),
        KnowledgeChunk(
            chunk_id="chunk_benchmarks",
            source_id="benchmarks_ec",
            source_title="Continuous Optimization Benchmarks",
            content="Benchmark landscapes evaluate multimodal challenges such as Rastrigin, Ackley, and discrete OneMax problems.",
            section_path=["Benchmarks"],
        ),
    ]


def test_tokenization_preserves_technical_identifiers(tokenizer: ECBM25Tokenizer) -> None:
    text = (
        "Comparing (1+1)-ES and NSGA-II against CMA-ES on Rastrigin, Ackley, "
        "and OneMax using SBX, PMX, and 1/5th rule with mutation and crossover fitness."
    )
    tokens = tokenizer.tokenize(text)

    # Every key EC technical term must be preserved in normalized token sequence
    expected_terms = [
        "(1+1)-es",
        "nsga-ii",
        "cma-es",
        "rastrigin",
        "ackley",
        "onemax",
        "sbx",
        "pmx",
        "1/5th",
        "mutation",
        "crossover",
        "fitness",
    ]
    for term in expected_terms:
        assert term in tokens, f"Expected '{term}' in tokens, but got: {tokens}"


def test_case_normalization(tokenizer: ECBM25Tokenizer) -> None:
    upper_tokens = tokenizer.tokenize("CMA-ES SPEA2 NSGA-II")
    lower_tokens = tokenizer.tokenize("cma-es spea2 nsga-ii")
    mixed_tokens = tokenizer.tokenize("Cma-Es Spea2 Nsga-Ii")

    assert upper_tokens == lower_tokens == mixed_tokens


def test_empty_query_and_empty_corpus(tokenizer: ECBM25Tokenizer) -> None:
    empty_index = BM25Index(tokenizer=tokenizer)
    # Search on empty index
    assert empty_index.search("NSGA-II") == []

    # Search with empty query on populated index
    populated_index = BM25Index(tokenizer=tokenizer)
    populated_index.add_chunk(
        KnowledgeChunk(
            chunk_id="c1",
            source_id="s1",
            content="Genetic algorithms use fitness proportional selection.",
        )
    )
    assert populated_index.search("") == []
    assert populated_index.search("   ") == []


def test_exact_technical_term_retrieval(sample_ec_chunks: list[KnowledgeChunk]) -> None:
    index = BM25Index()
    index.add_chunks(sample_ec_chunks)
    retriever = BM25Retriever(index=index)

    # 1. Query for (1+1)-ES
    res_es = retriever.retrieve("(1+1)-ES 1/5th success rule", top_k=1)
    assert len(res_es) == 1
    assert res_es[0].chunk_id == "chunk_es_one_plus_one"

    # 2. Query for NSGA-II
    res_nsga2 = retriever.retrieve("NSGA-II Pareto non-dominated sorting", top_k=1)
    assert len(res_nsga2) == 1
    assert res_nsga2[0].chunk_id == "chunk_nsga2"

    # 3. Query for operators SBX and PMX
    res_ops = retriever.retrieve("SBX PMX crossover", top_k=1)
    assert len(res_ops) == 1
    assert res_ops[0].chunk_id == "chunk_operators"

    # 4. Query for benchmarks Rastrigin and Ackley
    res_bench = retriever.retrieve("Rastrigin Ackley landscapes", top_k=1)
    assert len(res_bench) == 1
    assert res_bench[0].chunk_id == "chunk_benchmarks"


def test_deterministic_ranking(sample_ec_chunks: list[KnowledgeChunk]) -> None:
    index = BM25Index()
    index.add_chunks(sample_ec_chunks)
    retriever = BM25Retriever(index=index)

    query = "crossover operators for genetic algorithms"
    run1 = [c.chunk_id for c in retriever.retrieve(query, top_k=3)]
    run2 = [c.chunk_id for c in retriever.retrieve(query, top_k=3)]
    assert run1 == run2, "BM25 retrieval ranking must be strictly deterministic"


def test_chunk_deletion_and_update(sample_ec_chunks: list[KnowledgeChunk]) -> None:
    index = BM25Index()
    index.add_chunks(sample_ec_chunks)
    assert index.doc_count == 5

    # Delete by chunk_id
    deleted = index.delete_chunk("chunk_cmaes")
    assert deleted is True
    assert index.doc_count == 4
    assert index.search("CMA-ES") == []

    # Delete non-existent
    assert index.delete_chunk("unknown_id") is False

    # Idempotent re-add
    re_added_chunk = sample_ec_chunks[1]
    index.add_chunk(re_added_chunk)
    assert index.doc_count == 5
    assert len(index.search("CMA-ES")) > 0


def test_index_persistence_save_and_load(sample_ec_chunks: list[KnowledgeChunk]) -> None:
    index = BM25Index()
    index.add_chunks(sample_ec_chunks)

    with tempfile.TemporaryDirectory() as tmpdir:
        index_file = Path(tmpdir) / "test_bm25_index.json"
        index.save(index_file)
        assert index_file.exists()

        loaded_index = BM25Index.load(index_file)
        assert loaded_index.doc_count == index.doc_count
        assert loaded_index.total_tokens == index.total_tokens

        # Search results must be identical between in-memory and loaded index
        original_res = index.search("NSGA-II non-dominated", top_k=3)
        loaded_res = loaded_index.search("NSGA-II non-dominated", top_k=3)

        assert [c.chunk_id for c, _ in original_res] == [c.chunk_id for c, _ in loaded_res]
        assert [s for _, s in original_res] == [s for _, s in loaded_res]
