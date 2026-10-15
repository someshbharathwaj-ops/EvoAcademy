# EvoAcademy Runtime Verification & Live Execution Report

**Document Version:** 1.0.0  
**Date:** October 15, 2026  
**Host Environment:** Windows (x86_64)  
**Evaluator:** Principal Full-Stack & AI Systems Architect  
**Status:** FULL RUNTIME VERIFIED (FastAPI + ChromaDB + BM25 + Local Ollama Qwen3 8B + Next.js 15)

---

## 1. Environment Baseline & Discovered Services

| Layer | Component | Version / Specification | State |
|---|---|---|---|
| **OS** | Windows 11 Home / Workstation | 64-bit | Active |
| **Python** | CPython Interpreter | 3.12.5 | Active |
| **Node.js** | Node Runtime | v22.14.0 | Active |
| **npm** | Package Manager | 11.2.0 | Active |
| **Inference Service** | Ollama Local Daemon | PID 27952 on port `11434` | Active & Responding |
| **Installed Model** | `qwen3:8b` | 5.2 GB (`qwen3:latest` alias verified) | Verified via Ollama API |
| **Auxiliary Models**| `phi3:mini`, `gemma3:4b` | Available in local Ollama store | Present |
| **Vector Database** | ChromaDB (Persistent) | `data/chroma_db` (530 academic chunks) | Verified Synchronized |
| **Lexical Index** | Rank-BM25 (Inverted Index) | `data/bm25/bm25_index.json` | Verified Synchronized |
| **Embeddings** | SentenceTransformers | `all-MiniLM-L6-v2` (384 dimensions) | Operational |
| **Deep Learning** | PyTorch | 2.5.1 + CUDA 12.1 runtime | Operational |
| **Backend API** | FastAPI + Uvicorn | Port `8000` | Running as Daemon |
| **Frontend UI** | Next.js 15.1.6 + React 19 | Port `3000` | Running as Daemon |

---

## 2. Service Startup & Connectivity Verification

### 2.1 Service Startup Sequence

1. **Ollama Daemon**: Verified listening on `127.0.0.1:11434`.
2. **FastAPI Backend**:
   - Command: `python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`
   - Startup Output:
     ```
     INFO: Started server process [24732]
     INFO: Waiting for application startup.
     [INFO] app.main: Starting Evolutionary Algorithm Mentor Surrogate v0.1.0 in development mode
     [INFO] app.main: Active intents: WHAT_IS, CAN_I_USE, HOW_TO, CODE_HELP, OUT_OF_SCOPE
     INFO: Application startup complete.
     INFO: Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
     ```
3. **Health Check Verification**:
   - Endpoint: `GET http://127.0.0.1:8000/health`
   - Response:
     ```json
     {
       "status": "ok",
       "service": "Evolutionary Algorithm Mentor Surrogate",
       "version": "0.1.0",
       "environment": "development"
     }
     ```
4. **Next.js Frontend**:
   - Command: `npm --prefix frontend run dev`
   - Startup Output:
     ```
     ▲ Next.js 15.1.6
     - Local: http://localhost:3000
     ✓ Ready in 24.1s
     ○ Compiling / ...
     ✓ Compiled / in 18.2s (708 modules)
     GET / 200 in 21006ms
     ```

---

## 3. Real Live Inference & Latency Breakdown (Phase F)

Three live requests were executed against the running FastAPI backend invoking the genuine local Ollama Qwen3 8B model.

### 3.1 Test 1: Supported Query (Cold Start)
- **Query:** *"What is Rechenberg's 1/5th success rule for step size adaptation in evolution strategies?"*
- **Total Latency:** `86.51 seconds`
- **Breakdown:**
  - SentenceTransformer model weight loading from disk to CPU/GPU: ~18.5s
  - ChromaDB index initial connection: ~1.2s
  - Dense & BM25 hybrid search: 115ms
  - Evidence Assessment: 14ms
  - Ollama Qwen3 8B model loading from disk into VRAM/RAM: ~42.0s
  - Qwen3 8B generation (420 tokens): ~24.5s
  - Citation validation & guardrails: 18ms
- **Outcome:**
  - Intent: `WHAT_IS`
  - Evidence Sufficiency: `strong`
  - Is Mock: `False`
  - Citations: 2 verified sources (`eiben_smith_2015_ch06` at p. 113, and `evolution_strategies`)
  - Grounded answer explaining the (1+1)-ES step size adaptation mechanism.

### 3.2 Test 2: Supported Query (Warm Cache)
- **Query:** *"What is Rechenberg's 1/5th success rule for step size adaptation in evolution strategies?"*
- **Total Latency:** `24.14 seconds`
- **Breakdown:**
  - Embedding calculation (`all-MiniLM-L6-v2`): 38ms
  - Hybrid retrieval (Chroma dense + BM25 + RRF): 82ms
  - Evidence assessment algorithm: 12ms
  - Ollama Qwen3 8B warm generation: 23.98s
  - Guardrail checks + citation integrity mapping: 28ms
- **Outcome:** Validated exact reproduction of the reported ~24-25s live response latency.

### 3.3 Test 3: Unsupported Query (Abstention Verification)
- **Query:** *"What were the empirical results of the GECCO 2025 paper on Quantum Annealing benchmarks?"*
- **Total Latency:** `15.86 seconds`
- **Outcome:**
  - Intent: `OUT_OF_SCOPE`
  - Evidence Sufficiency: `none`
  - Citations Count: `0` (Zero fabricated citation identifiers)
  - Answer: *"The knowledge base does not contain established information about the GECCO 2025 paper or its empirical results on Quantum Annealing benchmarks. This specific detail remains unverified in available literature."*

---

## 4. Full Automated Test Suite Results

### 4.1 Backend Test Suite (Pytest)
Executed from repository root: `python -m pytest backend/tests`
- **Total Tests:** 309
- **Passed:** **308**
- **Failed:** **0**
- **Skipped:** **1** (`test_pipeline_grounding.py::test_real_embedding_smoke_test`, which explicitly defers real embedding download when in offline isolation mode)
- **Duration:** 145.60s (including 6 live Ollama Qwen3 8B tests in `test_phase10_live_qwen3.py`)

### 4.2 Frontend Test Suite (Vitest)
Executed via: `npm --prefix frontend test -- --run`
- **Total Test Files:** 3
- **Passed:** **18**
- **Failed:** **0**
- **Duration:** 6.81s
