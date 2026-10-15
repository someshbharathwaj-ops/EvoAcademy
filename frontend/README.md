# EvoAcademy Frontend — Student Experience & AI Mentor Workspace

The frontend for **EvoAcademy** is a Next.js 15 web application designed specifically as an AI learning workspace for Evolutionary Algorithms (EAs).

---

## 🌟 Key Features

- **Evidence-Grounded AI Mentor**: Integrates directly with the FastAPI backend (`/api/v1/ask`) powered by hybrid retrieval (ChromaDB + BM25) and Qwen3 8B via Ollama.
- **Pedagogical Teaching Modes**:
  - `WHAT_IS` — Foundational concepts and intuitive explanations.
  - `CAN_I_USE` — Algorithm suitability, constraints, and trade-offs.
  - `HOW_TO` — Procedural implementations and worked steps.
  - `CODE_HELP` — Progressive debugging hints without giving away answers immediately.
- **Evidence Sufficiency Transparency**: Clearly distinguishes `strong`, `partial`, and `none` evidence status based on corpus grounding.
- **Citation & Provenance Drawer**: Interactive drawer displaying citation titles, authors, publication years, sections, excerpted chunks, and printed vs. PDF page ranges.
- **Mathematical & Technical Formatting**: Safe LaTeX notation rendering (`$f(x)$`, `$$\sigma_{t+1}$$`) and code blocks with syntax styling and one-click copy.
- **Robust Error Handling**: Distinct UX treatment for Model Unavailable (HTTP 503), Backend Offline, Client Timeouts (with AbortController), and actionable Retry triggers.
- **Real-Time Health Status**: Live polling of backend connectivity (`/api/v1/health`) via an indicator pill in the navigation header.

---

## 🚀 Getting Started

### 1. Prerequisites

- **Node.js**: v18.18+ (tested on Node.js v20+)
- **EvoAcademy FastAPI Backend**: Running on `http://127.0.0.1:8000`
- **Ollama**: Running with `qwen3:8b` model pulled

### 2. Environment Configuration

Copy `.env.example` to `.env.local`:

```bash
cp .env.example .env.local
```

Default configuration:
```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

### 3. Installation

```bash
npm install
```

### 4. Running the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### 5. Running Tests

Execute the Vitest test suite:

```bash
npm run test
```

### 6. Production Build

Verify the production build:

```bash
npm run build
npm start
```
