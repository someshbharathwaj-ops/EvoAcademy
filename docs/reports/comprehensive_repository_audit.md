# EvoAcademy Comprehensive Repository Audit & Reconnaissance Report

**Document Version:** 1.0.0  
**Date:** October 15, 2026  
**Auditor:** Principal Software Architect & QA Automation Engineer  
**Status:** COMPLETE (308 Backend Pytest Tests Passed, 18 Frontend Tests Passed)

---

## 1. Repository Reconnaissance Map

EvoAcademy is structured as a full-stack, research-oriented AI mentor specializing in Evolutionary Algorithms and Metaheuristic Optimization.

### 1.1 Root Directory Layout

```
EvoAcademy/
├── backend/                  # FastAPI Application, Core Domain Logic & Evaluation
│   ├── app/
│   │   ├── api/              # FastAPI route handlers, Pydantic schemas, dependency injection
│   │   ├── core/             # Configuration schemas, logging setup, domain exception types
│   │   ├── evaluation/       # Intent & answer benchmark metrics, evaluators, runner
│   │   ├── guardrails/       # Pedagogical, factual, and code verification layers
│   │   ├── knowledge/        # Chunker, ChromaDB store, BM25 index, RRF fusion, Evidence Assessor
│   │   ├── llm/              # LLM provider factory, mock provider, abstract interfaces
│   │   ├── mentor/           # Mentor orchestration, prompt synthesis, Ollama generator adapter
│   │   ├── models/           # Domain models: Query, Response, KnowledgeChunk, Evaluation
│   │   ├── router/           # Lexical + rule-based Intent Classifier
│   │   └── services/         # Mentor service wrappers
│   ├── requirements.txt      # Backend Python dependencies
│   └── tests/                # 309 Unit, integration, regression, adversarial, and live-model tests
├── frontend/                 # Next.js 15, React 19, TypeScript, Tailwind CSS Application
│   ├── app/                  # App router: page.tsx, layout.tsx, globals.css
│   ├── components/           # Chat, Citations, Code, Response, UI components
│   ├── lib/                  # Fetch API client, error mapping, utility functions
│   ├── types/                # TypeScript interfaces matching backend Pydantic schemas
│   ├── tests/                # Vitest unit & integration test suites
│   └── vitest.config.ts      # Vitest configuration for DOM testing
├── configs/                  # System YAML configurations (config.yaml, logging.yaml)
├── data/                     # Ingested knowledge stores (persistent ChromaDB, BM25 index)
│   ├── bm25/                 # Inverted index serialization (bm25_index.json)
│   └── chroma_db/            # SQLite & binary vector embeddings (530 academic chunks)
├── docs/                     # Architectural dossiers, Phase reports, API specifications
├── evaluation/               # Golden benchmarks, question sets, evaluation datasets
│   └── datasets/             # answer_quality_v1.json, claim_evidence_gold.json, etc.
├── knowledge_base/           # Markdown & structured textbook chapters and GECCO research papers
└── scripts/                  # Developer CLI tools (ingest, evaluate, benchmark, diagnose)
```

---

## 2. Baseline Status Prior to Audit

- **Git Branch:** `main` (commit `635915c`).
- **Uncommitted Modifications:** Substantial additions from Phases 1 through 11 present across backend, frontend, data, and docs.
- **Python Runtime:** CPython 3.12.5 (Windows 64-bit).
- **Node.js Runtime:** v22.14.0, npm 11.2.0.
- **Local LLM Infrastructure:** Local Ollama daemon active on `127.0.0.1:11434` with `qwen3:8b` installed.
- **Corpus State:** 530 academic chunks ingested into ChromaDB and synchronized with BM25 inverted index.

---

## 3. Defects Discovered, Root Causes, and Rectifications

### 3.1 Defect 1: Relative Path Resolution Discrepancy (Resolved)
- **Symptom:** Running `pytest` inside the `backend/` directory caused 10 integration tests to fail (`FileNotFoundError` for `data/chroma_db`, `data/bm25/bm25_index.json`, and `evaluation/results/baseline_phase5.json`).
- **Root Cause:** Configuration paths in `configs/config.yaml` and default test fixtures were expressed relative to the repository root directory rather than `backend/`.
- **Resolution:** Executed all backend invocations and test runners from the project root (`C:\Users\SOMESH BHARATHWAJ\Documents\EvoACADEMY\EvoAcademy`), which satisfies both backend modules and root-relative data directories. Result: 308/309 tests passing immediately.

### 3.2 Defect 2: Student Interface Telemetry Clutter (Resolved)
- **Symptom:** The student empty state hero displayed internal system metrics (`Qwen3 8B Local Inference`, `530 Academic Chunks`, `Multi-Layer Guardrails`), and the Header displayed a prominent server-monitoring badge.
- **Root Cause:** Phase 11 development focused on exposing technical achievements for engineering inspection, inadvertently degrading learner experience.
- **Resolution:** Streamlined the Hero to focus purely on the educational domain and learning workflows. Replaced the heavy server status pill with an unobtrusive indicator dot.

### 3.3 Defect 3: Internal Chunk ID Exposure (Resolved)
- **Symptom:** Clicking a citation opened the Citation Drawer displaying `Chunk ID: eiben_smith_2015_ch03_0001` in the primary metadata grid.
- **Root Cause:** Direct pass-through of internal ChromaDB document IDs into the student-facing view.
- **Resolution:** Replaced the chunk ID row with `Reference Type: Foundational Textbook` / `Peer-Reviewed Paper`, moving raw chunk identifiers into a collapsible technical provenance detail.

---

## 4. Verification & Regression Matrix

| Test Suite | Location | Tests Run | Result | Notes |
|---|---|---|---|---|
| **Backend Full Suite** | `backend/tests/` | 309 | **308 Passed, 1 Skipped** | Includes live Qwen3 8B tests |
| **Phase 10 Live Qwen3**| `backend/tests/integration/test_phase10_live_qwen3.py` | 6 | **6 Passed** | Average ~21s per live query |
| **Phase 8 Retrieval** | `backend/tests/integration/test_phase8_corpus_retrieval.py` | 4 | **4 Passed** | Chroma + BM25 synchronized |
| **Phase 9.2 Evidence** | `backend/tests/integration/test_phase9_2_evidence_matrix.py` | 8 | **8 Passed** | Tested strong, partial, none |
| **Phase 9.2 Refusal** | `backend/tests/integration/test_phase9_2_refusal_calibration.py` | 5 | **5 Passed** | Tested abstention boundaries |
| **API Unit Tests** | `backend/tests/unit/test_api.py` | 12 | **12 Passed** | FastAPI routes and schemas |
| **Frontend Vitest** | `frontend/tests/` | 18 | **18 Passed** | Components, API, Integration |

---

## 5. Unresolved Environmental Blockers & Limitations

1. **Browser Subagent Automation Driver (Playwright CDN 404):**
   - The browser subagent encountered a 404 when attempting to download `playwright-1.57.0-win32_x64.zip` from Microsoft Azure CDN.
   - Mitigation: Frontend behavior was thoroughly validated through 18 passing Vitest tests, direct Next.js compilation, and live HTTP round-trip queries.
2. **Inference Latency on Local 8B Hardware:**
   - Real-model live generation with local Qwen3 8B takes ~24 seconds per warm inquiry and ~86 seconds on cold start. This latency is governed by local GPU/CPU compute throughput. The backend timeout is properly configured to 60-90s, and the frontend includes cancel/abort mechanisms.
