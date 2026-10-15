# EvoAcademy — Project Overview

**Document Version:** 1.0.0  
**Project:** EvoAcademy (Evolutionary Algorithm Mentor Surrogate)  
**Repository:** `someshbharathwaj-ops/EvoAcademy`  
**License:** MIT  

---

## 1. Executive Summary & Purpose

**EvoAcademy** is a specialized, research-grade pedagogical AI mentor designed to teach **Evolutionary Computation (EC)** and **Evolutionary Algorithms (EAs)**.

Unlike generic conversational Large Language Models (LLMs) or off-the-shelf Retrieval-Augmented Generation (RAG) chatbots that summarize search results or provide unconstrained code dumps, EvoAcademy is architected around **pedagogical scaffolding**, **mechanistic explanation**, and **strict evidence grounding**.

The system addresses three critical failure modes observed when engineering students and researchers use general-purpose AI for evolutionary algorithms:
1. **The "Turnkey Code Dump" Trap:** Novice learners asking for algorithmic help are frequently handed full Python implementations that obscure the underlying stochastic mechanics, leading to fragile mental models and uncalibrated hyperparameters.
2. **The "Silver Bullet" Fallacy (No Free Lunch Violations):** Generic models frequently declare an algorithm (such as NSGA-II or Differential Evolution) "the best approach" without evaluating problem landscape characteristics (modality, convexity, evaluation cost, constraint topology).
3. **Hallucinated Theory & Citations:** Models fabricate citations, misattribute canonical formulas (e.g., Schema Theorem, $1/5$-th success rule), or hallucinate convergence proofs.

EvoAcademy solves these challenges through a hybrid architecture combining local open-weights language models (Qwen3 8B via Ollama), hybrid semantic and lexical retrieval (ChromaDB + BM25), multi-stage guardrails, and human-in-the-loop interactive learning options.

---

## 2. Target Audience & Educational Personas

EvoAcademy is engineered for three distinct learner cohorts:

```mermaid
graph TD
    Learner[Learner Cohort] --> Undergrad[Undergraduate & Beginner Learners]
    Learner --> Grad[Graduate Students & Researchers]
    Learner --> Pract[Practitioners & ML Engineers]

    Undergrad --> U1[Conceptual Intuition]
    Undergrad --> U2[Socratic Scaffolding]
    Undergrad --> U3[Toy Binary Examples]

    Grad --> G1[Formal Mathematical Definitions]
    Grad --> G2[Citation Provenance & Page References]
    Grad --> G3[Theoretical Proofs & Schemata]

    Pract --> P1[Algorithm Selection & Fitness Landscapes]
    Pract --> P2[Hyperparameter Calibration]
    Pract --> P3[Diagnostic Debugging of Premature Convergence]
```

1. **Undergraduate Students:** Learning fundamental stochastic search heuristics, selection mechanisms (roulette wheel, tournament, truncation), variation operators (1-point, uniform, polynomial crossover, Gaussian mutation), and genetic drift.
2. **Graduate Researchers:** Investigating multi-objective evolutionary optimization (Pareto dominance, hypervolume indicator, NSGA-II, SPEA2), continuous estimation of distribution algorithms (CMA-ES), and theoretical bounds.
3. **Machine Learning Engineers:** Implementing surrogate-assisted optimization, evolutionary neural architecture search (NAS), and hyperparameter tuning under strict evaluation budgets.

---

## 3. Core Capabilities & Pedagogical Features

### 3.1 Four Structured Pedagogical Teaching Modes
Every learner inquiry is automatically classified into one of four domain-specific intents defined in `app/models/query.py`:

| Intent Mode | Pedagogical Objective | Mentor Behavioral Policy |
| :--- | :--- | :--- |
| **`WHAT_IS`** | Conceptual explanation & foundations | Provides a formal definition, pedagogical intuition, illustrative toy example (e.g., binary chromosome), and algorithmic significance. Never dumps turnkey code. |
| **`CAN_I_USE`** | Applicability & algorithm selection | Evaluates problem landscape characteristics (modality, constraints, noise, evaluation budget) against inductive biases. Enforces No Free Lunch theorem. |
| **`HOW_TO`** | Procedural step-by-step guidance | Decomposes implementation into problem formulation, representation design, operator pairing, and convergence monitoring. |
| **`CODE_HELP`** | Diagnostic debugging & troubleshooting | Diagnoses premature convergence, loss of diversity, or selection pressure imbalance using a Socratic hint ladder rather than immediate full turnkey solutions. |

### 3.2 Evidence Grounding & Sufficiency Assessment
Before any response is generated, retrieved literature chunks from the verified knowledge corpus are evaluated by the **Evidence Assessor** (`app/knowledge/evidence_assessor.py`):
- **`STRONG`:** Abundant literature support directly answering the query. Citations are verified and linked.
- **`PARTIAL`:** Literature covers related concepts but lacks specific empirical validation. The mentor answers with a transparent limitation warning.
- **`NONE`:** Out-of-scope or ungrounded inquiry. The mentor explicitly acknowledges the lack of corpus evidence without fabricating facts or citations.

### 3.3 Interactive Learning Options
- **Clickable Socratic Follow-Up Inquiries:** Responses conclude with a forward-looking Socratic inquiry. Clicking or pressing Enter on the inquiry populates the question composer for further exploration without auto-submitting.
- **Individually Clickable Guided Action Steps:** Concrete advice steps are transformed into natural-language questions (via `actionStepToQuestion` in `frontend/lib/utils.ts`), enabling one-click drill-downs into hyperparameter tuning or diversity monitoring.
- **Slide-Over Citation Drawer:** Verified literature citations can be clicked to inspect source titles, authors, publication years, exact printed/PDF page ranges, and chunk text.

---

## 4. Current Implementation Status

| Milestone | Status | Description |
| :--- | :---: | :--- |
| **Phase 1: Project Setup** | Completed | Clean repository architecture, configuration schema, interfaces, and development tooling. |
| **Phase 2: Ingestion Pipeline** | Completed | Markdown chunker, metadata extraction, vector database embedding, and indexing CLI. |
| **Phase 3: Hybrid Retrieval** | Completed | ChromaDB dense search + BM25 sparse lexical search combined with Reciprocal Rank Fusion (RRF). |
| **Phase 4: Intent Classification** | Completed | Rule-based and pattern-assisted intent classifier with multi-turn context awareness. |
| **Phase 5: Evidence Assessment** | Completed | Lexical overlap, semantic coherence, and thresholding for grounded answers. |
| **Phase 6: Multi-Model Generation** | Completed | Pluggable generator architecture with deterministic mock baseline and Ollama local model generator. |
| **Phase 7: Guardrails & Validation** | Completed | Post-generation factual guardrail (No Free Lunch checks), Python syntax AST validator, and citation integrity checker. |
| **Phase 8: Literature Corpus** | Completed | 17 textbook chapters (Eiben & Smith) and 3 GECCO 2025 research papers ingested into ChromaDB. |
| **Phase 9: Evaluation Suite** | Completed | Benchmark datasets, automated evaluator, regression testing, and evaluation metrics. |
| **Phase 10: Local Qwen3 8B** | Completed | Live local inference via Ollama with structured JSON schemas and DeepSeek thinking token filtering. |
| **Phase 11: Next.js Web Interface** | Completed | Dual-pane workspace with conversation sidebar, dark-slate UI, citation drawer, and markdown math rendering. |
| **Phase 12: Clickable Options & Memory** | Completed | Multi-turn chat persistence in localStorage, clickable Socratic inquiries, and clickable guided action steps. |

---

## 5. Technology Stack Summary

```mermaid
graph LR
    subgraph Frontend["Frontend (Next.js 14)"]
        React[React 18 / TypeScript]
        Tailwind[Tailwind CSS]
        Lucide[Lucide Icons]
        KaTeX[KaTeX / React-Markdown]
        Vitest[Vitest / Testing Library]
    end

    subgraph Backend["Backend (FastAPI / Python 3.12)"]
        FastAPI[FastAPI / Uvicorn]
        Pydantic[Pydantic v2]
        Chroma[ChromaDB]
        ST[sentence-transformers]
        BM25[Rank-BM25]
        Pytest[Pytest Suite]
    end

    subgraph LocalLLM["Local Inference (Ollama)"]
        Ollama[Ollama Server]
        Qwen[Qwen3 8B Model]
    end

    Frontend -- REST API (HTTP 8000) --> Backend
    Backend -- REST API (HTTP 11434) --> LocalLLM
```

- **Backend Framework:** FastAPI, Uvicorn, Python 3.12
- **Data Validation & Schemas:** Pydantic v2
- **Vector Database:** ChromaDB (persistent local SQLite/parquet storage)
- **Sparse Index:** Custom BM25 implementation (`app/knowledge/bm25.py`)
- **Embeddings:** `sentence-transformers` (`all-MiniLM-L6-v2`, 384-dimensional)
- **Local LLM Engine:** Ollama with `qwen3:8b` (supports defensive JSON schema generation)
- **Frontend Framework:** Next.js 14 (App Router), React 18, TypeScript
- **Styling:** Tailwind CSS (bespoke dark slate palette, cyan accents, glassmorphic header)
- **Math & Markdown:** `react-markdown`, `remark-gfm`, `remark-math`, `rehype-katex`
- **Testing:** Pytest (319 tests backend), Vitest (45 tests frontend)

---

## 6. Known System Limitations

1. **Hardware Dependencies for Local LLM:** Local inference with `qwen3:8b` requires at least 8 GB of unified memory (Apple Silicon) or 6 GB of VRAM (NVIDIA CUDA). On CPU-only environments, token generation takes 15–25 seconds per turn.
2. **Literature Corpus Scope:** The current verified literature corpus comprises 17 textbook chapters from Eiben & Smith (*Introduction to Evolutionary Computing*) and 3 GECCO 2025 conference papers. Inquiries outside these domains (e.g., Genetic Programming or Swarm Intelligence) trigger appropriate literature absence warnings.
3. **Client-Side Session Storage:** Conversation history is currently persisted in the browser's `localStorage`. Multi-device synchronization and server-side user authentication are planned for future phases.
4. **Synchronous REST Contract:** Generation is executed as a standard HTTP POST request. Server-Sent Events (SSE) streaming for real-time token rendering is slated for subsequent architecture iterations.
