# EvoAcademy — Knowledge Base & Hybrid RAG Architecture

**Document Version:** 1.0.0  
**Status:** Ingested, Indexed, & Verified  
**Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)  
**Vector Store:** ChromaDB (local persistence at `data/chroma_db`)  
**Lexical Store:** BM25Okapi (persisted at `data/bm25/bm25_index.json`)  

---

## 1. Verified Literature Corpus

The EvoAcademy knowledge base is grounded in academic literature on Evolutionary Computation, comprising canonical textbooks and recent peer-reviewed conference publications:

```mermaid
graph TD
    Corpus[EvoAcademy Knowledge Corpus] --> Textbook[Canonical Textbook 17 Chapters]
    Corpus --> Papers[GECCO 2025 Research Papers 3 Papers]
    Corpus --> Curated[Curated Markdown Modules]

    Textbook --> T1[Eiben & Smith 2015: Introduction to Evolutionary Computing]
    T1 --> T1_Ch[Chapters 1 through 17: Representation, Selection, Operators, Multi-Objective, Theory]

    Papers --> P1[Glasmachers: VMES for Multi-Objective Optimization]
    Papers --> P2[Karns & Desell: Asynchronous Evolutionary Algorithms]
    Papers --> P3[Kenny, Ray & Singh: L-Shaped Fitness Landscaping]

    Curated --> C1[Genetic Algorithms Fundamentals]
    Curated --> C2[Evolution Strategies & 1/5th Rule]
    Curated --> C3[Differential Evolution]
    Curated --> C4[Genetic Operators & Chromosome Schemes]
    Curated --> C5[Multi-Objective Optimization & NSGA-II]
```

### Manifest of Knowledge Assets:
1. **Canonical Textbook Chapters (`knowledge_base/textbook/`):**
   - 17 structured chapters spanning representation, variation operators, fitness landscapes, parameter control, constraint handling, co-evolution, and theory.
2. **GECCO 2025 Papers (`knowledge_base/papers/`):**
   - High-impact recent papers on multi-objective optimization, asynchronous evolution, and complex search landscapes.
3. **Fundamentals & Algorithm Deep-Dives (`knowledge_base/fundamentals/`, `knowledge_base/algorithms/`, `knowledge_base/operators/`):**
   - In-depth algorithmic references with formal pseudocode and mathematical formulations.
4. **Source Metadata (`knowledge_base/metadata/sources.json`):**
   - Canonical metadata records capturing authors, titles, publication venues, years, and printed vs. PDF pagination alignments.

---

## 2. Ingestion & Semantic Chunking Pipeline

Knowledge ingestion is orchestrated via `scripts/ingest.py` and executed using the `MarkdownChunker` (`app/knowledge/chunker.py`):

```mermaid
graph LR
    Doc[Markdown Document] --> Chunker[MarkdownChunker]
    Chunker --> HeaderTrack[Header Hierarchy Tracker]
    Chunker --> BlockProtect[Code & Math Block Protector]
    Chunker --> TokenCount[400-Token Bounded Chunks]
    Chunker --> Overlap[60-Token Sliding Overlap]
    
    Overlap --> Embed[Embedder all-MiniLM-L6-v2]
    Embed --> Chroma[(ChromaDB Dense Index)]
    
    Overlap --> Tokenize[Tokenize & Stem]
    Tokenize --> BM25[(BM25 Lexical Index)]
```

### Ingestion Specifications:
- **Header Path Tracking:** Every chunk retains its full structural hierarchy (e.g., `Chapter 3 > Section 3.2 > Selection Mechanisms > Tournament Selection`).
- **Code & Equation Block Integrity:** Fenced code blocks (` ```python ... ``` `) and display mathematics (`$$ ... $$`) are never severed across chunk boundaries; chunks expand dynamically to keep blocks intact.
- **Target Size:** Nominal target of 400 tokens (~1,600 characters) with a 60-token (~240 characters) sliding overlap.
- **Deduplication:** Document content hashes prevent duplicate chunks during re-indexing.

---

## 3. Hybrid Dense-Sparse Retrieval Architecture

Relying exclusively on dense vector embeddings often leads to false negatives on specific mathematical notation or algorithm acronyms (e.g., *NSGA-II*, *CMA-ES*, *SPEA2*, *$\mu+\lambda$*). EvoAcademy resolves this by fusing dense and sparse search passes:

```mermaid
graph TD
    Query[Learner Query] --> DensePass[Dense Retrieval: ChromaDB]
    Query --> SparsePass[Sparse Retrieval: BM25Okapi]

    DensePass -->|all-MiniLM-L6-v2 Cosine Similarity| DenseResults[Top-10 Dense Chunks]
    SparsePass -->|Lexical Term Frequency & Inverted Index| SparseResults[Top-10 BM25 Chunks]

    DenseResults --> RRF[Reciprocal Rank Fusion k=60]
    SparseResults --> RRF

    RRF --> ReRanked[Fused & Re-Ranked Candidate Chunks]
    ReRanked --> Cutoff[Top-5 Final Chunks]
```

### Reciprocal Rank Fusion (RRF) Formulation:
For each chunk $d \in D$:

$$RRF\_Score(d) = \frac{1.0}{60 + r_{dense}(d)} + \frac{1.0}{60 + r_{bm25}(d)}$$

Where $r_{dense}(d)$ and $r_{bm25}(d)$ are the 1-based ranks of document chunk $d$ in the respective retrieval passes. Chunks absent from a retrieval pass receive $r(d) = \infty$.

---

## 4. Evidence Sufficiency Assessment

Before generating an answer, the retrieved chunks are evaluated by the **Evidence Assessor** (`app/knowledge/evidence_assessor.py`):

```mermaid
graph TD
    Chunks[Top-5 Chunks] --> ScoreLex[Lexical Overlap & Keyword Density]
    Chunks --> ScoreSem[Dense Cosine Distance]

    ScoreLex --> Combiner[Evidence Sufficiency Evaluator]
    ScoreSem --> Combiner

    Combiner --> Threshold{Evaluated Score}
    Threshold -->|Score >= 0.70| Strong[EvidenceSufficiency.STRONG]
    Threshold -->|0.45 <= Score < 0.70| Partial[EvidenceSufficiency.PARTIAL]
    Threshold -->|Score < 0.45| None[EvidenceSufficiency.NONE]
```

- **`STRONG`:** The retrieved literature contains direct, authoritative coverage of the query concepts. The mentor generates a fully grounded response with verified citations.
- **`PARTIAL`:** The literature covers related concepts or high-level principles but lacks the specific empirical context requested. The mentor generates a qualified response accompanied by a limitation warning.
- **`NONE`:** The query falls outside the knowledge base. The mentor explicitly acknowledges the lack of literature support and avoids fabricating citations.

---

## 5. Citation Management & Provenance Tracking

The **Citation Manager** (`app/knowledge/citation_manager.py`) ensures that all claims reference authoritative sources:

1. **Source Resolution:** Maps chunk source IDs (`eiben_smith_2015`) to canonical metadata records.
2. **Page Range Alignment:** Distinguishes between physical printed book page numbers and digital PDF page offsets:
   ```ts
   // Example Page Provenance
   pp. 25–28 • PDF pp. 45–48
   ```
3. **Citation Provenance Guardrail:** Validates that chunk IDs referenced in the generated completion actually exist in the retrieved evidence set, stripping or flagging any fabricated references.

---

## 6. How to Re-Index Knowledge Assets

To ingest new or modified markdown documents into the local ChromaDB and BM25 indexes:

```bash
# Run standard ingestion with local sentence-transformers
python scripts/ingest.py

# Force full re-indexing from scratch
python scripts/ingest.py --force-reload

# Run fast mock ingestion for CPU-constrained test environments
python scripts/ingest.py --provider mock
```
