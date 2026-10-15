# Knowledge Architecture & Ingestion Pipeline

The **Evolutionary Algorithm Mentor Surrogate** relies on an evolving, authoritative knowledge base grounded in verified literature rather than open-web hallucinations.

---

## 1. End-to-End Knowledge Pipeline

The lifecycle of knowledge assets follows an eleven-stage pipeline:

```
[1. Source Acquisition]
          |
          v
[2. Ingestion & File Handling]
          |
          v
[3. Parsing & Structure Extraction] (Extract sections, formulas, theorems)
          |
          v
[4. Normalization] (Clean encoding, standardize LaTeX math notation)
          |
          v
[5. Metadata Extraction] (Authors, DOI/ISBN, year, venue, algorithm tags)
          |
          v
[6. Scientific Validation] (Verify peer-review status, validation date)
          |
          v
[7. Semantic Chunking] (Hierarchical chunking by concept/section)
          |
          v
[8. Indexing] (Dense embedding vectors + Sparse BM25 lexical index)
          |
          v
[9. Hybrid Retrieval] (Top-K recall via vector distance & keyword match)
          |
          v
[10. Evidence Selection & Reranking] (Cross-encoder relevance & source weighting)
          |
          v
[11. Response Generation & Citation] (Prompt injection + academic citation linkage)
```

---

## 2. Supported Knowledge Source Types

The system categorizes sources into nine distinct `SourceType` artifacts:

1. **Textbooks**: Foundational literature (e.g., *Introduction to Evolutionary Computing* by Eiben & Smith; *Genetic Algorithms in Search, Optimization, and Machine Learning* by Goldberg).
2. **Research Papers**: Landmark papers establishing core algorithms (e.g., Holland 1975, Storn & Price 1997 on Differential Evolution, Hansen & Ostermeier 2001 on CMA-ES).
3. **Conference Proceedings**: Peer-reviewed conference publications (GECCO, IEEE CEC, PPSN, EvoStar).
4. **Journal Articles**: Seminal journal publications (IEEE Transactions on Evolutionary Computation, Evolutionary Computation - MIT Press, ACM TELO).
5. **Surveys & Comprehensive Overviews**: State-of-the-art reviews on constraint handling, surrogate-assisted optimization, multi-objective methods.
6. **Documentation**: Official API specifications for standard libraries (DEAP, PyGAD, Pagmo/Pygmo, Nevergrad, Optuna).
7. **Benchmark Results**: Standardized benchmark archives (BBOB/COCO, CEC Competition suites, ZDT/DTLZ test suites).
8. **Datasets**: Landscape data and convergence traces from empirical studies.
9. **Verified Examples**: Peer-reviewed, verified implementation recipes with known optimal baselines.

---

## 3. Provenance, Versioning, and Source Metadata

Every ingested document requires a strictly typed `KnowledgeSource` record:

```yaml
source_id: "eiben_smith_2015_intro_ec"
title: "Introduction to Evolutionary Computing"
source_type: "TEXTBOOK"
authors:
  - "A.E. Eiben"
  - "J.E. Smith"
publication_year: 2015
url: "https://doi.org/10.1007/978-3-662-44874-8"
version: "2nd Edition"
date_added: "2026-09-25T00:00:00Z"
date_verified: "2026-09-25T00:00:00Z"
metadata:
  publisher: "Springer"
  isbn: "978-3-662-44873-1"
  topics:
    - "genetic_algorithms"
    - "evolution_strategies"
    - "differential_evolution"
    - "fitness_landscapes"
```

---

## 4. Grounding and Verifiable Citations

Retrieved chunks are passed along with query prompts to enable deterministic attribution. Responses include structured `Citation` references indicating exact source IDs, chunks, and confidence levels, allowing both automated guardrails and human learners to verify claims directly against authoritative literature.

---

## 5. Phase 7: Hybrid Retrieval Architecture (Dense + BM25 + RRF)

To accurately retrieve educational knowledge involving exact algorithm acronyms (e.g. `(1+1)-ES`, `NSGA-II`, `CMA-ES`, `SPEA2`), operators (`SBX`, `PMX`), equations, and rules (`1/5th rule`), EvoAcademy implements hybrid retrieval combining dense vector similarity with lexical BM25 search via Reciprocal Rank Fusion.

### 5.1 Architecture & Query Flow
```
User Query
    │
    ▼
Query Validation & Normalization
    ├──► Dense Retrieval (ChromaDB + SentenceTransformers / MiniLM) ──► Top-K Dense Candidates
    └──► Sparse Retrieval (BM25Okapi + ECBM25Tokenizer)            ──► Top-K BM25 Candidates
                               │
                               ▼
            Reciprocal Rank Fusion (RRF)
                RRF(d) = Σ (w_r / (k + rank_r(d)))
                               │
                               ▼
        Deduplication, Score Normalization, Tie-Breaking
                               │
                               ▼
            Evidence Assessment (EvidenceAssessor)
                               │
                               ▼
              Mentor Pipeline & Guardrail Suite
```

### 5.2 Evolutionary Computation BM25 Tokenizer
Standard NLP tokenizers indiscriminately strip punctuation and split technical identifiers, turning `(1+1)-ES` into `["1", "1", "es"]` and deleting `1/5th`. `ECBM25Tokenizer` utilizes targeted regex matching to preserve:
- Parenthesized algorithms: `(1+1)-ES`, `(μ/μ_I, λ)-CMA-ES`
- Hyphenated technical acronyms: `NSGA-II`, `CMA-ES`, `SPEA2`
- Fractional heuristics and rules: `1/5th rule`
- Benchmark landscapes: `Rastrigin`, `Ackley`, `OneMax`, `Griewank`
- Recombination operators: `SBX`, `PMX`, `OX`, `CX`

### 5.3 Reciprocal Rank Fusion Formula
For document $d$ across retrieval lists $R = \{\text{dense}, \text{bm25}\}$:
$$\operatorname{RRF}(d) = \sum_{r \in R} \frac{w_r}{k + \operatorname{rank}_r(d)}$$
- $k$: Configurable smoothing constant (default: `60`)
- $w_r$: Constituent weight (default: `1.0` for dense, `1.0` for BM25)
- Rank tie-breaking: `(-rrf_score, min_rank, chunk_id)`

### 5.4 Index Lifecycle & CLI
- **Ingestion & Sync**: `python scripts/ingest.py --rebuild-bm25` extracts Markdown chunks, embeds into ChromaDB, and updates `data/bm25/bm25_index.json`.
- **Search CLI**: `python scripts/search_knowledge.py "query" --mode [hybrid|dense|bm25]`
- **Evaluation**: `python scripts/evaluate_retrieval.py` benchmarks Recall@k, Precision@k, MRR, and Latency.

