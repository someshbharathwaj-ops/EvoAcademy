# EvoAcademy — Evidence-Grounded AI Mentor for Evolutionary Algorithms

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js: 14](https://img.shields.io/badge/Next.js-14%20(App%20Router)-black.svg)](https://nextjs.org/)
[![Model: Qwen3 8B](https://img.shields.io/badge/Model-Qwen3%208B%20(Ollama)-orange.svg)](https://ollama.com/)
[![Tests: 364 Passing](https://img.shields.io/badge/Tests-364%20Passing%20(100%25)-brightgreen.svg)]()

> **EvoAcademy** is a specialized, research-grade AI mentor for **Evolutionary Computation (EC)** and **Evolutionary Algorithms (EAs)**.
> Grounded in 17 textbook chapters and recent GECCO 2025 literature, EvoAcademy uses hybrid dense-sparse retrieval (ChromaDB + BM25), multi-stage guardrails (No Free Lunch checks, Python AST validation), local open-weights inference (Qwen3 8B via Ollama), and an interactive dual-pane Next.js workspace with clickable Socratic inquiries and guided action steps.

---

## 🌟 Why EvoAcademy?

Generic LLMs frequently fail when teaching evolutionary computation:
1. **The Turnkey Code Trap:** They dump complete Python code rather than teaching the underlying stochastic mechanisms, population dynamics, or selection pressure.
2. **The "Silver Bullet" Fallacy:** They violate the **No Free Lunch theorem** by declaring an algorithm universally superior without evaluating fitness landscape topology.
3. **Hallucinated Citations:** They invent papers, author names, and non-existent mathematical schemata.

**EvoAcademy enforces genuine pedagogical scaffolding:**
- **4 Structured Teaching Modes:** Conceptual (`WHAT_IS`), Applicability (`CAN_I_USE`), Procedural (`HOW_TO`), and Code Diagnostics (`CODE_HELP`).
- **Hybrid Dense-Sparse RAG:** Fuses ChromaDB dense vector search (`all-MiniLM-L6-v2`) and BM25Okapi lexical matching via Reciprocal Rank Fusion (RRF).
- **Evidence Sufficiency Scoring:** Evaluates retrieved evidence into `STRONG`, `PARTIAL`, or `NONE` before generation, refusing to fabricate claims when evidence is absent.
- **Interactive Socratic Inquiries & Action Steps:** Clickable inquiry buttons and action steps that transform into natural follow-up questions without auto-submitting.
- **Zero Cloud API Leakage:** Operates purely locally on your workstation via Ollama open-weights models.

---

## 🏗️ Architecture Overview

```mermaid
graph TB
    subgraph Presentation["Presentation Tier (Next.js 14 / TypeScript)"]
        UI[Dual-Pane Web Workspace]
        Sidebar[Conversation Thread Sidebar]
        Composer[Controlled Question Composer]
        Drawer[Provenance Citation Drawer]
    end

    subgraph Service["Application & API Gateway Tier (FastAPI / Python 3.12)"]
        API[FastAPI Gateway /api/v1/ask]
        Health[Health Telemetry /api/v1/health]
        Router[Intent Classifier]
        Assessor[Evidence Sufficiency Assessor]
        Guardrails[Guardrail Suite: NFL & AST Validator]
        CitationMgr[Citation Manager]
    end

    subgraph Knowledge["Knowledge & Retrieval Tier"]
        Chroma[(ChromaDB Dense Vector Store)]
        BM25[(BM25Okapi Sparse Inverted Index)]
        Fusion[Reciprocal Rank Fusion RRF k=60]
    end

    subgraph Inference["Local Model Inference (Ollama)"]
        Ollama[[Local Ollama Daemon qwen3:8b]]
        Mock[[Deterministic Baseline Surrogate]]
    end

    UI --> API
    Composer --> API
    Sidebar --> API
    API --> Router
    Router --> Fusion
    Fusion --> Chroma
    Fusion --> BM25
    Fusion --> Assessor
    Assessor --> Ollama
    Assessor -.-> Mock
    Ollama --> Guardrails
    Mock --> Guardrails
    Guardrails --> CitationMgr
    CitationMgr --> Drawer
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.12+**
- **Node.js 18+ & npm**
- **Ollama** installed ([ollama.com](https://ollama.com))

### 1. Clone & Set Up Backend
```bash
git clone https://github.com/someshbharathwaj-ops/EvoAcademy.git
cd EvoAcademy

# Create and activate virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Pull Qwen3 8B via Ollama
```bash
# Ensure Ollama daemon is running, then pull the target model
ollama pull qwen3:8b
```

### 3. Ingest Knowledge Assets
```bash
# Ingest 17 textbook chapters and 3 GECCO 2025 papers into ChromaDB & BM25
python scripts/ingest.py
```

### 4. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### 5. Launch EvoAcademy Locally

**Terminal 1 (FastAPI Backend):**
```bash
$env:PYTHONPATH='backend'; python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
*Backend runs on: `http://127.0.0.1:8000` (API Docs: `http://127.0.0.1:8000/docs`)*

**Terminal 2 (Next.js Frontend):**
```bash
npm --prefix frontend run dev
```
*Frontend runs on: `http://localhost:3000`*

---

## 🧪 Comprehensive Verification Suite

EvoAcademy includes a 100% passing test suite across both frontend and backend:

### Backend Tests (Pytest — 319 Tests)
```bash
$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit backend/tests/integration
```
- **Coverage:** Unit tests for chunking, BM25, RRF fusion, evidence assessment, citation validation, adversarial cases, No Free Lunch compliance, and live local model inference.
- **Pass Rate:** 319 passed, 1 skipped (0 failed).

### Frontend Tests (Vitest — 45 Tests)
```bash
npm --prefix frontend test -- --run
```
- **Coverage:** Clickable Socratic inquiry populating, Guided Action Step question transformations, keyboard activation (Enter/Space), sidebar thread isolation, and citation drawer page rendering.
- **Pass Rate:** 45 passed across 6 test suites (100% pass rate).

---

## 📚 Complete Project Documentation

| Document | Focus & Description |
| :--- | :--- |
| [`docs/PROJECT_OVERVIEW.md`](docs/PROJECT_OVERVIEW.md) | Educational purpose, target learners, question taxonomy, and system milestones. |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Component responsibilities, detailed sequence diagrams, and dataflow specifications. |
| [`docs/BACKEND_GUIDE.md`](docs/BACKEND_GUIDE.md) | FastAPI routing, `MentorOrchestrator`, generator interfaces, and error taxonomy. |
| [`docs/FRONTEND_GUIDE.md`](docs/FRONTEND_GUIDE.md) | Next.js 14 App Router, component tree, controlled state flow, and styling. |
| [`docs/KNOWLEDGE_BASE_AND_RAG.md`](docs/KNOWLEDGE_BASE_AND_RAG.md) | Ingestion pipeline, MarkdownChunker, dense-sparse hybrid retrieval, and RRF. |
| [`docs/MODEL_AND_PROMPTS.md`](docs/MODEL_AND_PROMPTS.md) | Ollama Qwen3 8B setup, untrusted reference framing, and JSON schemas. |
| [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) | Endpoint specifications, Pydantic schemas, and request/response examples. |
| [`docs/TESTING_AND_EVALUATION.md`](docs/TESTING_AND_EVALUATION.md) | Pytest & Vitest harnesses, gold datasets, and quantitative benchmark metrics. |
| [`docs/SETUP_AND_TROUBLESHOOTING.md`](docs/SETUP_AND_TROUBLESHOOTING.md) | Installation instructions, environment configs, and verified bug solutions. |
| [`docs/DEVELOPMENT_GUIDE.md`](docs/DEVELOPMENT_GUIDE.md) | Developer standards, adding new literature, and extending intent classifiers. |
| [`docs/SECURITY_AND_LIMITATIONS.md`](docs/SECURITY_AND_LIMITATIONS.md) | Threat modeling, indirect prompt injection defense, and AST safety. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contribution guidelines, branching rules, and Conventional Commit standards. |

---

## 🔒 Security & Privacy

- **Local Execution:** All model inference runs locally via Ollama. No user inquiries or literature text are shared with third-party commercial cloud APIs.
- **Indirect Prompt Injection Defense:** All retrieved knowledge chunks are wrapped in explicit untrusted delimiters with anti-override instructions.
- **Non-Executing Static AST Analysis:** Generated Python snippets are validated strictly via Python's `ast.parse()`. No untrusted code is ever executed via `eval()` or `exec()`.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
