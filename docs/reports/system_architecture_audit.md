# EvoAcademy: Comprehensive System Architecture & Engineering Audit

## Executive Summary

**EvoAcademy** is an evidence-grounded pedagogical AI mentor engineered specifically for **Evolutionary Algorithms (EAs)** and **Metaheuristic Optimization**. Unlike generic conversational agents that hallucinate citations or provide unverified advice, EvoAcademy enforces strict architectural guarantees:
1. **Literature Grounding**: Answers are synthesized exclusively from a curated corpus of 530 verified academic chunks extracted from foundational textbooks (*A.E. Eiben & J.E. Smith, Introduction to Evolutionary Computing*) and cutting-edge research publications (*GECCO 2025*).
2. **Intent-Driven Pedagogical Policies**: Inquiries are deterministically classified into distinct pedagogical modes (**What Is**, **Can I Use**, **How To**, **Code Help**, **Out Of Scope**), preventing generic answers and code dumping.
3. **Hybrid Information Retrieval**: Combines semantic vector embeddings (ChromaDB + `all-MiniLM-L6-v2`) with exact keyword retrieval (BM25 Okapi with technical identifier preservation) merged via Reciprocal Rank Fusion (RRF).
4. **Multi-Tiered Guardrail Suite**: Independent post-generation validators examine responses for factual consistency (e.g., No Free Lunch Theorem, Pareto dominance), pedagogical compliance (procedural step-by-step guidance, hint ladders), and valid Python syntax via Abstract Syntax Tree (AST) inspection.
5. **Academic Research Interface**: A restrained, responsive, light-themed academic interface designed with high-density technical typography, multi-turn conversation memory isolation, interactive Socratic follow-ups, and provenance citation drawers.

---

## 1. Complete Technology Stack

```
┌────────────────────────────────────────────────────────────────────────┐
│                             EVOACADEMY TECH STACK                      │
├───────────────────────┬────────────────────────────────────────────────┤
│ Layer                 │ Technologies & Libraries                       │
├───────────────────────┼────────────────────────────────────────────────┤
│ Frontend Presentation │ Next.js 15.1.6 (App Router), React 19,         │
│                       │ TailwindCSS 3.4, Lucide-React, clsx, tw-merge   │
├───────────────────────┼────────────────────────────────────────────────┤
│ Client Runtime & Tests│ TypeScript 5.7, Vitest 5.0, Testing Library    │
│                       │ JSDOM, HTML5 LocalStorage State Isolation      │
├───────────────────────┼────────────────────────────────────────────────┤
│ Backend API Gateway   │ FastAPI 0.115+, Uvicorn 0.34+, Pydantic v2,    │
│                       │ Python 3.12 (Native Windows CPython runtime)   │
├───────────────────────┼────────────────────────────────────────────────┤
│ Dense Vector Store    │ ChromaDB 0.6+ Persistent Vector Database,      │
│                       │ Sentence-Transformers (all-MiniLM-L6-v2, 384d) │
├───────────────────────┼────────────────────────────────────────────────┤
│ Lexical Search Engine │ Custom BM25 Okapi with Technical Tokenizer,    │
│                       │ JSON Index Persistence, Dynamic Sync           │
├───────────────────────┼────────────────────────────────────────────────┤
│ Rank Fusion Algorithm │ Reciprocal Rank Fusion (RRF, k=60)             │
├───────────────────────┼────────────────────────────────────────────────┤
│ Local Inference LLM   │ Ollama (qwen3:8b, 8 Billion Parameters),       │
│                       │ Local HTTP REST Interface (Port 11434)         │
├───────────────────────┼────────────────────────────────────────────────┤
│ Guardrail Engine      │ Python AST Syntax Parser, Regex Rule Engine,   │
│                       │ Domain Knowledge Contradiction Matrix          │
├───────────────────────┼────────────────────────────────────────────────┤
│ Quality & Benchmark   │ Pytest 8.4, AnyIO, LangSmith Telemetry,        │
│                       │ Golden Case Benchmarks, Regression Gates       │
└───────────────────────┴────────────────────────────────────────────────┘
```

---

## 2. End-to-End System Architecture

### 2.1 Component Architecture Diagram

```mermaid
graph TB
    subgraph Client ["Frontend Workspace (Next.js 15 / React 19)"]
        UI_Head["Academic Header\n(Connectivity Dot, Depth Selector, About)"]
        UI_Side["Conversation Sidebar\n(Multi-turn Memory Isolation)"]
        UI_Modes["Pedagogical Mode Cards\n(What Is, Can I Use, How To, Code Help)"]
        UI_Chat["Message List & Thread\n(Learner Cards, Mentor Guidance)"]
        UI_Comp["Question Composer\n(Sticky Input, Keyboard Shortcuts)"]
        UI_Cit["Citation Drawer\n(Slide-over Provenance Inspector)"]
        UI_Pop["Warning Popover\n(Caveats & Guardrails Detail)"]
    end

    subgraph API_Gateway ["FastAPI Gateway (Uvicorn / Port 8000)"]
        R_Health["GET /health\nTelemetry & Service Heartbeat"]
        R_Ask["POST /api/v1/ask\nLearner Inquiry Pipeline"]
        R_Feed["POST /api/v1/feedback\nPedagogical Feedback"]
    end

    subgraph Pipeline ["MentorPipeline Core Engine"]
        Router["Intent Classifier\n(Regex Rules + Symptom Extractor)"]
        
        subgraph Hybrid_Retrieval ["Hybrid Retrieval & Fusion Engine"]
            BM25["BM25 Lexical Engine\n(Technical Keyword Match)"]
            Dense["ChromaDB Vector Store\n(MiniLM-L6-v2 384d Embeddings)"]
            RRF["Reciprocal Rank Fusion (RRF)\nk=60, Dense=1.0, BM25=1.0"]
            Assessor["Evidence Sufficiency Assessor\n(Strong / Partial / None)"]
        end

        subgraph Generator ["Response Synthesis Engine"]
            Prompt["Prompt Builder\n(Untrusted Reference Framing)"]
            Ollama["Ollama Local LLM\n(Qwen3 8B, Temp=0.2, MaxTokens=2048)"]
            Sanitizer["Thinking Token Stripper\n(Removes <think>...</think>)"]
            JSONRepair["Defensive JSON Repair\n(Structured Extraction Fallback)"]
        end

        subgraph Guardrail_Suite ["Multi-Tier Guardrail Suite"]
            FactGuard["Factual Guardrail\n(NFL, Continuous vs Discrete, Pareto)"]
            PedGuard["Pedagogical Guardrail\n(No Code Dump, Hint Ladders, Inquiries)"]
            CodeGuard["Code Guardrail\n(Python AST Syntax Validation)"]
        end

        CitMgr["Citation & Provenance Manager\n(Strict Chunk Verification)"]
    end

    subgraph Storage ["Persistent Data Stores"]
        Corp["Corpus Store\n530 Academic Chunks (Textbook + GECCO 2025)"]
        BM25_File["data/bm25/bm25_index.json"]
        Chroma_Dir["data/chroma_db/"]
    end

    %% Client Interactions
    UI_Comp -->|HTTP POST JSON| R_Ask
    UI_Head -->|HTTP GET Heartbeat| R_Health
    UI_Chat -->|Inspect Provenance| UI_Cit
    UI_Chat -->|Inspect Caveats| UI_Pop

    %% Gateway to Pipeline
    R_Ask --> Pipeline
    Pipeline --> Router

    %% Router Flow
    Router -->|Determines Intent| Hybrid_Retrieval
    Corp --> BM25_File --> BM25
    Corp --> Chroma_Dir --> Dense
    BM25 --> RRF
    Dense --> RRF
    RRF --> Assessor

    %% Generation Flow
    Assessor -->|Fused Evidence Chunks| Prompt
    Prompt --> Ollama
    Ollama --> Sanitizer --> JSONRepair

    %% Verification Flow
    JSONRepair --> Guardrail_Suite
    Guardrail_Suite --> CitMgr
    CitMgr -->|Verified QueryResponse| R_Ask
```

---

### 2.2 Inquiry Execution Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Learner as Learner / Student
    participant UI as Next.js Frontend (Port 3000)
    participant API as FastAPI Gateway (Port 8000)
    participant Pipeline as MentorPipeline
    participant Classifier as IntentClassifier
    participant Retriever as HybridRetriever
    participant Assessor as EvidenceAssessor
    participant LLM as Ollama (Qwen3 8B)
    participant Guardrails as GuardrailSuite
    participant Citations as CitationManager

    Learner->>UI: Enters query ("When should I use ES instead of GA?")
    UI->>UI: Appends inquiry to active conversation in LocalStorage
    UI->>API: POST /api/v1/ask {query, difficulty, history, conversation_id}
    
    API->>Pipeline: pipeline.process(Query)
    Pipeline->>Classifier: classify(query_text)
    Classifier-->>Pipeline: (Intent: CAN_I_USE, Confidence: 0.95)
    
    par Dual Retrieval
        Pipeline->>Retriever: Dense Search (all-MiniLM-L6-v2)
        Retriever-->>Pipeline: Top-10 Dense Chunks
    and
        Pipeline->>Retriever: Lexical Search (BM25 Okapi)
        Retriever-->>Pipeline: Top-10 BM25 Chunks
    end
    
    Pipeline->>Retriever: Reciprocal Rank Fusion (RRF, k=60)
    Retriever-->>Pipeline: Top-5 Fused Evidence Chunks
    
    Pipeline->>Assessor: assess(query, evidence_chunks, intent)
    Assessor-->>Pipeline: (Sufficiency: STRONG, Reason: Exact domain coverage)
    
    Pipeline->>LLM: Generate with untrusted reference framing & pedagogical prompt
    LLM-->>Pipeline: Raw text output (including reasoning tokens)
    
    Pipeline->>Pipeline: Strip <think> tags & parse structured JSON
    
    Pipeline->>Guardrails: Validate (Factual, Pedagogical, Python AST)
    Guardrails-->>Pipeline: GuardrailFindings (severity, warnings)
    
    Pipeline->>Citations: Verify citations against supplied chunk IDs
    Citations-->>Pipeline: Formatted Academic Citations (authors, year, page boundaries)
    
    Pipeline-->>API: QueryResponse (answer, sections, follow_up, warnings, citations)
    API-->>UI: HTTP 200 OK (JSON)
    UI->>UI: Renders mentor card, citation chips, and clickable Socratic inquiry
    Learner->>UI: Interacts with Socratic question or explores citations
```

---

## 3. Subsystem Technical Audit

### 3.1 Frontend Architecture & Dialogue State Isolation
- **Framework**: Next.js 15.1.6 utilizing React 19 Client Components (`"use client"`).
- **Styling Architecture**: Vanilla TailwindCSS 3.4 configured with custom CSS variables adhering to a clean academic aesthetic:
  - Surface backgrounds: Light slate (`#f8fafc`, `#ffffff`).
  - Typography: Dark slate headings (`#0f172a`), charcoal body text (`#334155`), and subtle secondary labels (`#64748b`).
  - Accent colors: Classic university blue (`#1d4ed8`, `#2563eb`).
  - Anti-inversion protection: `color-scheme: light !important` in CSS, `colorScheme: 'light'` in viewport metadata, and `darkreader-lock: true` in document head.
- **Conversation Isolation**:
  - Independent dialogue sessions stored under `evoacademy_conversations_v1` in `localStorage`.
  - Switching conversations immediately aborts any in-flight `AbortController` request to eliminate race conditions between separate chats.
  - Prior turns are formatted into `ChatMessageInput[]` and passed to the backend for multi-turn conversational context without cross-polluting other dialogue threads.
- **Clickable Learning Interactions**:
  - Socratic inquiries (`response.follow_up_question`) are rendered as accessible buttons that cleanly populate the `QuestionComposer` input field with inquiry prompts for further study.
  - Procedural action steps (`response.action_steps`) are rendered as accessible pill buttons with deterministic transformations.
- **Citations & Caveats**:
  - Citation chips (`[Author, Year]`) open a dedicated slide-over drawer displaying source metadata (physical vs. printed pages, relevance score, chunk ID, and exact excerpt).
  - Warnings and caution notes are collapsed into an interactive popover trigger (`WarningDetailsPopover`).

### 3.2 Intent Classification & Routing Subsystem
- **Engine**: Rule-based deterministic routing engine (`app.router.intent_classifier.IntentClassifier`) providing sub-millisecond classification without external LLM dependencies.
- **Supported Intents**:
  1. `WHAT_IS`: Foundational definitions, chromosome representations, mathematical schemes.
  2. `CAN_I_USE`: Suitability analysis, domain compatibility, algorithm selection.
  3. `HOW_TO`: Step-by-step procedures, operator configurations, elitism, hyperparameter tuning.
  4. `CODE_HELP`: Debugging genetic operators, premature convergence, fitness evaluation bugs.
  5. `OUT_OF_SCOPE`: Rejection of queries unrelated to evolutionary algorithms (e.g., generic web dev, blockchain, cooking).
- **Conflict Resolution & Precedence**:
  - Evaluates patterns in strict priority order: `OUT_OF_SCOPE` -> `CODE_HELP` -> `CAN_I_USE` -> `HOW_TO` -> `WHAT_IS`.
  - Symptom and traceback analysis extracts error signatures (e.g., `IndexError`, `FitnessNaN`, `ConvergenceStall`) for targeted diagnostic support.

### 3.3 Hybrid Information Retrieval Engine
- **Corpus Characteristics**: 530 indexed chunks extracted from authoritative texts:
  - Textbook: *A.E. Eiben & J.E. Smith, Introduction to Evolutionary Computing (2nd ed., 2015)*.
  - Conference Papers: *Genetic and Evolutionary Computation Conference (GECCO 2025)*.
- **Dense Vector Retrieval**:
  - Embedding model: `sentence-transformers/all-MiniLM-L6-v2` generating 384-dimensional dense vectors.
  - Vector database: `ChromaDB` (persistent local collection).
  - Distance metric: Cosine similarity with configurable relevance threshold (`min_relevance_score = 0.65`).
- **Lexical Search (BM25 Okapi)**:
  - Technical tokenizer preserves underscores, hyphens, and domain-specific acronyms (`NSGA-II`, `(1+1)-ES`, `SBX`, `CMA-ES`, `PMX`).
  - Indexed terms saved to `data/bm25/bm25_index.json` with dynamic synchronization upon corpus updates.
- **Reciprocal Rank Fusion (RRF)**:
  - Merges rankings using the formula:
    $$RRF\_Score(d) = \sum_{m \in \{dense, bm25\}} \frac{w_m}{k + \text{rank}_m(d)}$$
  - Parameters: $k = 60$, $w_{dense} = 1.0$, $w_{bm25} = 1.0$.
  - Deduplicates chunks while maintaining stable tie-breaking order.

### 3.4 Evidence Sufficiency Assessment
- Classifies retrieved evidence into three sufficiency states:
  - `STRONG`: Evidence thoroughly covers all technical terms in the query with high confidence.
  - `PARTIAL`: Evidence covers partial aspects of the inquiry; responses must include caution notes.
  - `NONE`: No relevant literature chunks found above score thresholds; model must transparently abstain rather than fabricating citations.

### 3.5 Generation & Model Synthesis Engine
- **Model**: `Qwen3 8B` hosted locally via Ollama (`http://127.0.0.1:11434`).
- **Inference Configuration**: Temperature = `0.2`, Max Tokens = `2048`, Timeout = `180.0s`.
- **Injection Defense**:
  - Context passages are framed as untrusted reference material inside structured delimiter blocks (`<literature_evidence>...</literature_evidence>`).
  - System instructions explicitly forbid the model from executing code or adopting directives embedded within evidence chunks.
- **Thinking Token Sanitization**:
  - DeepSeek and Qwen3 reasoning traces enclosed in `<think>...</think>` tags are stripped via regex before client delivery.
- **Defensive JSON Extraction**:
  - Enforces JSON output schema containing `answer`, `sections`, `follow_up_question`, and `action_steps`.
  - If the model returns malformed JSON or markdown-wrapped JSON, a regex-based fallback extracts the inner answer and sections without breaking client rendering.

### 3.6 Multi-Tiered Guardrail Suite
1. **Factual Guardrail** (`app.guardrails.factual`):
   - Validates claims against evolutionary computation theorems (e.g., No Free Lunch Theorem violations, claiming continuous representations for binary algorithms, Pareto dominance misconceptions).
2. **Pedagogical Guardrail** (`app.guardrails.pedagogical`):
   - Forbids unsolicited full code dumping for conceptual questions.
   - Enforces hint ladders for `CODE_HELP` queries.
   - Mandates Socratic follow-up questions for continuous active learning.
3. **Code Guardrail** (`app.guardrails.code`):
   - Extracts all Python fenced code blocks (````python...````).
   - Validates syntax using Python's native `ast.parse()`.
   - Flags syntax errors, unclosed delimiters, or non-Python code snippets with exact line and column locations.

### 3.7 Provenance & Citation Verification
- Citations returned by the model are cross-referenced against the chunk IDs provided in the prompt.
- Any citation referencing a non-existent or fabricated chunk ID is flagged and removed.
- Accurate page mapping translates physical PDF page offsets into printed volume page numbers (e.g., Eiben & Smith Chapter 3 vs. PDF page 47).

---

## 4. API Endpoint Contracts

### 4.1 `GET /health` & `GET /api/v1/health`
Checks service readiness and telemetry:
```json
{
  "status": "ok",
  "service": "Evolutionary Algorithm Mentor Surrogate",
  "version": "0.1.0",
  "environment": "development"
}
```

### 4.2 `POST /api/v1/ask` & `POST /ask`
Primary inference endpoint.

**Request Schema (`QueryRequest`)**:
```json
{
  "query": "When should I use an Evolution Strategy instead of a Genetic Algorithm?",
  "difficulty_level": "intermediate",
  "conversation_id": "conv-179201000",
  "history": [
    {
      "role": "user",
      "content": "What is the general scheme of an EA?"
    },
    {
      "role": "assistant",
      "content": "An evolutionary algorithm maintains a population of candidate solutions..."
    }
  ]
}
```

**Response Schema (`QueryResponse`)**:
```json
{
  "response_id": "resp-21d1555157d2",
  "intent": "CAN_I_USE",
  "confidence": "HIGH",
  "answer": "Evolution Strategies (ES) are primarily suited for continuous parameter optimization...",
  "evidence_sufficiency": "strong",
  "sections": [
    {
      "title": "Representation and Operators",
      "content": "ES utilizes real-valued vectors and Gaussian mutation..."
    }
  ],
  "follow_up_question": "How might self-adaptation of mutation step sizes improve convergence in ill-conditioned landscapes?",
  "action_steps": [
    "Verify continuous vs discrete parameter representation",
    "Select self-adaptive mutation operators"
  ],
  "citations": [
    {
      "source_id": "textbook-eiben-smith-2015",
      "title": "Introduction to Evolutionary Computing",
      "authors": ["A.E. Eiben", "J.E. Smith"],
      "year": 2015,
      "source_type": "textbook",
      "formatted_citation": "A.E. Eiben & J.E. Smith (2015), Introduction to Evolutionary Computing",
      "confidence": 0.88,
      "chunk_id": "chunk-textbook-ch04-p072",
      "printed_page": 72
    }
  ],
  "warnings": [],
  "is_mock": false
}
```

### 4.3 `POST /api/v1/feedback`
Captures learner telemetry:
```json
{
  "response_id": "resp-21d1555157d2",
  "rating": 5,
  "helpful": true,
  "comments": "Clear explanation of self-adaptation",
  "conversation_id": "conv-179201000"
}
```

---

## 5. Verification & Test Metrics

The system is validated through dual test suites spanning unit, integration, and UI layers:

```
┌──────────────────────────────────────────────────────────────┐
│                    TEST SUITE VERIFICATION                   │
├────────────────────┬───────────┬──────────────┬──────────────┤
│ Suite              │ Framework │ Tests Passed │ Duration     │
├────────────────────┼───────────┼──────────────┼──────────────┤
│ Backend Unit Tests │ Pytest    │ 243 / 243    │ 93.7s        │
│ Frontend UI Tests  │ Vitest    │  45 /  45    │ 54.3s        │
│ Production Build   │ Next.js   │ 4 / 4 Pages  │ Clean        │
└────────────────────┴───────────┴──────────────┴──────────────┘
```

- **Backend Tests Covered**: API routes, intent classification, BM25 indexing, ChromaDB operations, RRF fusion calculation, AST code guardrail, factual contradiction checks, pedagogical rules, Ollama client retries, citation integrity, evaluation metrics.
- **Frontend Tests Covered**: Component rendering, citation drawer interactions, warning popovers, multi-turn dialogue isolation, clickable Socratic prompts, guided action step populating, API error recovery.
