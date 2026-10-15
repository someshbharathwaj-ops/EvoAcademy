# EvoAcademy — Setup & Troubleshooting Guide

**Document Version:** 1.0.0  
**Operating Systems:** Linux (Ubuntu 22.04+), macOS (13+), Windows 11 (PowerShell / WSL2)  
**Python Version:** Python 3.12+  
**Node.js Version:** Node 18+ / npm 9+  

---

## 1. System Prerequisites

Before setting up EvoAcademy, ensure the following software is installed on your workstation:
1. **Python 3.12+:** Required for the FastAPI backend and scientific dependencies.
2. **Node.js 18+ & npm:** Required for the Next.js 14 frontend workspace.
3. **Ollama:** Required for local open-weights language model execution. Download from [ollama.com](https://ollama.com).
4. **Git:** For source control management.

---

## 2. Step-by-Step Installation

### Step 2.1 Clone the Repository
```bash
git clone https://github.com/someshbharathwaj-ops/EvoAcademy.git
cd EvoAcademy
```

### Step 2.2 Configure the Backend Python Environment
```bash
# Create a dedicated virtual environment
python -m venv .venv

# Activate the virtual environment
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
# On macOS / Linux:
source .venv/bin/activate

# Upgrade pip and install backend dependencies
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

### Step 2.3 Pull the Local Qwen3 8B Model
EvoAcademy uses Alibaba's `qwen3:8b` model for local inference:
```bash
# Ensure Ollama daemon is running in the background, then pull the model:
ollama pull qwen3:8b

# Verify availability:
ollama list
```

### Step 2.4 Ingest & Index the Knowledge Base
Build the local ChromaDB vector store and BM25 sparse index from the literature corpus:
```bash
# Run ingestion (extracts chunks, generates embeddings, builds indexes)
python scripts/ingest.py
```
*Expected Output:*
```text
Ingestion complete. Indexed 250+ chunks across 17 textbook chapters and 3 research papers.
ChromaDB persisted to: data/chroma_db
BM25 index persisted to: data/bm25/bm25_index.json
```

### Step 2.5 Configure & Build the Frontend
```bash
cd frontend
npm install
cd ..
```

---

## 3. Running EvoAcademy Locally

Running the application requires launching two lightweight processes:

### Terminal 1: FastAPI Backend
```bash
# From repository root:
$env:PYTHONPATH='backend'; python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
# On macOS / Linux:
PYTHONPATH=backend python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
- Access interactive Swagger documentation at: `http://127.0.0.1:8000/docs`
- Health endpoint: `http://127.0.0.1:8000/api/v1/health`

### Terminal 2: Next.js Frontend
```bash
# From repository root:
npm --prefix frontend run dev
```
- Access the web application at: `http://localhost:3000`

---

## 4. Verification & Health Checks

Verify your setup with these quick commands:

```bash
# 1. Check Backend Health
curl http://127.0.0.1:8000/api/v1/health

# 2. Run Backend Unit & Integration Tests
$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit

# 3. Run Frontend Component Tests
npm --prefix frontend test -- --run
```

---

## 5. Troubleshooting & Verified Solutions

### Issue 1: `ModelUnavailableError` / HTTP 503 "Failed to connect to Ollama"
- **Symptom:** The mentor returns a 503 error, or frontend shows a red "Model Service Unavailable" banner.
- **Cause:** The Ollama service daemon is not running on port 11434, or `qwen3:8b` has not been pulled.
- **Solution:**
  1. Open a terminal and run `ollama serve`.
  2. In another terminal, run `ollama run qwen3:8b` and verify you can chat with the model.
  3. Ensure `configs/config.yaml` specifies `base_url: "http://127.0.0.1:11434"`.

### Issue 2: Port Collision (Port 8000 or 3000 Already in Use)
- **Symptom:** `[Errno 10048] error while attempting to bind on address ('127.0.0.1', 8000): address already in use`.
- **Solution:**
  - Check for existing processes using port 8000 or 3000:
    ```powershell
    # Windows:
    Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess
    Stop-Process -Id <PID>
    # Linux / macOS:
    lsof -i :8000
    kill -9 <PID>
    ```

### Issue 3: ChromaDB Lock or Corrupted Index
- **Symptom:** `sqlite3.OperationalError: database is locked` during ingestion or query.
- **Solution:**
  - Close any dangling Python processes holding the ChromaDB handle.
  - Re-run ingestion with the force reload flag:
    ```bash
    python scripts/ingest.py --force-reload
    ```

### Issue 4: Frontend Cannot Reach Backend (CORS or Network Error)
- **Symptom:** Frontend displays a yellow or red banner: `Backend Disconnected: Failed to reach backend`.
- **Solution:**
  1. Confirm FastAPI is running on `http://127.0.0.1:8000`.
  2. Verify `frontend/.env.local` contains:
     ```env
     NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
     ```
  3. Restart the Next.js dev server after editing environment variables.

### Issue 5: Slow Inference on CPU Workstations
- **Symptom:** Inference takes 30+ seconds to generate answers.
- **Explanation:** Running an 8B parameter model purely on CPU without AVX-512 or GPU acceleration is computationally demanding.
- **Solution:**
  - For rapid automated testing and instant UI response, set the backend provider to mock in `configs/config.yaml`:
    ```yaml
    mentor:
      generator_provider: "mock"
    ```
  - This activates `DeterministicMockResponseGenerator`, providing instantaneous, grounded pedagogical answers without requiring GPU or active Ollama execution.
