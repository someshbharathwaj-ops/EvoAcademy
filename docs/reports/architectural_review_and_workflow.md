# Architectural Review & End-to-End Workflow Specification: EvoAcademy

**Target Project:** EvoAcademy — Evolutionary Algorithm Mentor Surrogate  
**Repository Working Directory:** `c:\Users\SOMESH BHARATHWAJ\Documents\EvoACADEMY\EvoAcademy`  
**Document Type:** Comprehensive Architectural Review & Workflow Specification  

---

## 1. Executive Summary & Design Philosophy

**EvoAcademy** is a domain-specialized, research-grounded AI mentor surrogate designed for education and research in **Evolutionary Computation (EC), Metaheuristic Optimization, and Natural Computing**.

Unlike conventional conversational chatbots that dump speculative code or hallucinate authoritative answers, EvoAcademy is designed around **epistemic discipline and pedagogical integrity**:
1. **Pedagogical Intent Prioritization:** It classifies inquiries into explicit educational intents (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`) before deciding how to teach.
2. **Deterministic Evidence Assessment:** Prior to generation, retrieved literature is quantitatively evaluated (`strong`, `partial`, `none`). If evidence is absent, the system explicitly acknowledges the gap or steers by fundamental theory rather than fabricating sources.
3. **Mechanical Citation Provenance:** Assertions are anchored to verified chunks from foundational textbooks (*Eiben & Smith, 2015*) and peer-reviewed research (*GECCO, IEEE TEVC*). A post-generation citation manager cross-checks cited chunks against actual retrieved IDs to eliminate hallucinations.
4. **Three-Tier Guardrail Suite:** Every candidate response passes through factual verification (e.g., No Free Lunch adherence, selection pressure dynamics), pedagogical validation (prevention of unsolicited turnkey code dumps), and Python AST syntax parsing.
5. **Multi-Turn Context Resolution:** Follow-up questions (e.g., *"Why is mutation needed?"*, *"Give me a simpler example"*) undergo anaphoric entity discovery across prior conversational turns to prevent context drift.

---

## 2. High-Level System Architecture

EvoAcademy is structured as a decoupled, three-tier microservice architecture:

```mermaid
flowchart TD
    subgraph PresentationTier ["1. Presentation Tier (Next.js 15.1.6 / React 19)"]
        UI["Student Workspace UI"]
        Sidebar["Conversation Sidebar (Multi-Turn Threads)"]
        Composer["Adaptive Question Composer"]
        Drawer["Interactive Citation Drawer"]
        Popover["Warning & Evidence Details Popover"]
    end

    subgraph APITier ["2. Application & Orchestration Tier (FastAPI)"]
        FastAPIApp["FastAPI Gateway (/api/v1/ask, /health, /api/v1/feedback)"]
        Pipeline["MentorPipeline (Central Coordinator)"]
        Router["IntentClassifier"]
        ContextResolver["Multi-Turn Context & Anaphora Resolver"]
    end

    subgraph KnowledgeTier ["3. Knowledge & Retrieval Engine (Dense + Sparse Hybrid RAG)"]
        Retriever["KnowledgeRetriever (Hybrid Fusion)"]
        DenseStore[("ChromaDB Vector Store (384-d all-MiniLM-L6-v2)")]
        SparseStore[("BM25 Inverted Index (Technical Lexicon)")]
        RRF["Reciprocal Rank Fusion (RRF k=60)"]
        Assessor["EvidenceAssessor (Coverage & Lexical Overlap)"]
        CitationMgr["CitationManager & SourceManager"]
    end

    subgraph GenerationTier ["4. Inference & Model Abstraction Tier"]
        GenSelector["get_response_generator Factory"]
        OllamaGen["OllamaResponseGenerator (qwen3:8b)"]
        MockGen["DeterministicMockResponseGenerator"]
        UntrustedFraming["Untrusted Reference Framing"]
    end

    subgraph GuardrailTier ["5. Verification & Safety Tier"]
        FactualGuard["FactualGuardrail (NFL Theorem, Pareto)"]
        PedagogicalGuard["PedagogicalGuardrail (Socratic Hints, Anti-Code Dump)"]
        CodeASTGuard["CodeGuardrail (Python AST Static Parsing)"]
    end

    UI --> Composer
    Composer -->|"POST /api/v1/ask"| FastAPIApp
    Sidebar <-->|"Conversation State Sync"| UI
    FastAPIApp --> Pipeline
    Pipeline --> ContextResolver
    ContextResolver --> Router
    Pipeline --> Retriever
    Retriever --> DenseStore
    Retriever --> SparseStore
    DenseStore & SparseStore --> RRF
    RRF --> Assessor
    Assessor --> Pipeline
    Pipeline --> GenSelector
    GenSelector --> OllamaGen
    GenSelector --> MockGen
    OllamaGen --> UntrustedFraming
    OllamaGen -->|"Raw Structured Completion"| GuardrailTier
    MockGen -->|"Candidate Content"| GuardrailTier
    FactualGuard & PedagogicalGuard & CodeASTGuard -->|"Findings & Remediations"| Pipeline
    Pipeline --> CitationMgr
    CitationMgr --> Drawer
    Pipeline -->|"Grounded QueryResponse JSON"| FastAPIApp
    FastAPIApp -->|"Render Response Card"| UI
```

---

## 3. Core Component Breakdown

### 3.1 Presentation Tier (`frontend/`)
* **Stack:** Next.js `15.1.6` (App Router), React `19`, TypeScript `5.7`, Tailwind CSS `3.4`, Lucide icons.
* **Component Architecture:**
  * `ConversationSidebar`: Manages multiple concurrent conversation threads saved to browser `localStorage`, supporting dynamic session switching, conversation pruning, and deterministic thread title synthesis (`generateDeterministicTitle`).
  * `MessageList` & `MessageItem`: Renders rich pedagogical response cards with difficulty badges, intent chips, structured sections (*Definition*, *Intuition*, *Algorithmic Steps*), interactive code tabs, and Socratic follow-up suggestions.
  * `QuestionComposer`: Auto-resizing textarea supporting keyboard submissions, multi-line edits (`Shift + Enter`), and automatic focus synchronization when clicking Socratic prompts or recommended follow-up questions.
  * `CitationDrawer`: Slide-over drawer displaying publication metadata, full author lists, DOI/ISBN references, printed vs. PDF page offsets, and exact chunk excerpts.
  * `WarningDetailsPopover`: Non-intrusive indicator disclosing operational notices (e.g., partial evidence coverage, mock fallback mode, or active pedagogical cautions).

### 3.2 Application & Orchestration Tier (`backend/app/`)
* **`app.api.routes`**: Exposes REST endpoints (`/api/v1/ask`, `/ask`, `/health`, `/api/v1/health`, `/api/v1/feedback`) with Pydantic v2 schemas (`QueryRequest`, `QueryResponse`, `HealthResponse`, `FeedbackRequest`).
* **`app.mentor.pipeline.MentorPipeline`**: The single orchestrator tying together:
  1. Input sanitization and bounded conversation history trimming (`_prepare_conversation_history`, retaining at most the last 6 messages while preventing duplicate trailing user turns).
  2. Contextual reference resolution (`_resolve_retrieval_query`, re-writing anaphoric queries like *"why is mutation needed?"* with the discovered EA entity from prior turns).
  3. Knowledge retrieval dispatching to dense and sparse backends.
  4. Evidence coverage evaluation.
  5. Multi-prompt generation with prompt injection protection.
  6. Interceptor guardrails and citation validation.
* **`app.router.intent_classifier.IntentClassifier`**:
  * Employs deterministic regex heuristics and a domain-specific Evolutionary Computation keyword ontology (`EC_KEYWORDS`, covering algorithms, operators, fitness landscapes, researchers, and problem structures).
  * Assigns numerical confidence scores (`classify_with_confidence`) and routes queries into 5 canonical intents:
    * `WHAT_IS`: Conceptual foundations, definitions, and intuition.
    * `CAN_I_USE`: Fitness landscape suitability and algorithm selection.
    * `HOW_TO`: Procedural formulations, parameter tuning, and pseudocode skeletons.
    * `CODE_HELP`: Socratic hint ladders for operator debugging (no complete turnkey solutions).
    * `OUT_OF_SCOPE`: Friendly boundary redirection avoiding unrelated topics.

### 3.3 Hybrid Knowledge & Retrieval Tier (`backend/app/knowledge/`)
* **Dual Indexing Engine:**
  * **Dense Store:** ChromaDB running `all-MiniLM-L6-v2` (384-dimensional dense vectors) to capture semantic similarity.
  * **Sparse Store:** Inverted BM25 index (`data/bm25/bm25_index.json`) storing exact technical nomenclatures (e.g., `(mu, lambda)-es`, *Rechenberg*, *SBX*).
  * **Reciprocal Rank Fusion (RRF):** Merges dense and sparse candidates (`dense_candidate_k=10`, `bm25_candidate_k=10`, `rrf_k=60`, `dense_weight=1.0`, `bm25_weight=1.0`) using:
    $$RRF\_Score(d) = \sum_{m \in \{dense, bm25\}} \frac{w_m}{k_{rrf} + r_m(d)}$$
* **`EvidenceAssessor`**: Evaluates whether retrieved chunks genuinely answer the prompt using configurable thresholds (`strong_threshold=0.65`, `partial_threshold=0.20`) and lexical term coverage (`_compute_term_coverage`) after stripping `COMMON_STOPWORDS` and checking specific entities and author-only false matches.
* **`CitationManager`**: Verifies via `validate_citations` that every citation emitted by the generator maps to a genuine retrieved chunk ID and registered source in `SourceManager`. Fabricated IDs are stripped before reaching the client.

### 3.4 Inference & Generator Abstraction (`backend/app/mentor/generator.py`)
* **`BaseResponseGenerator` Contract:** Decouples model inference from pipeline mechanics, returning normalized `GeneratedContent`.
* **`OllamaResponseGenerator`:**
  * Connects to local Ollama daemon (`http://127.0.0.1:11434`) hosting **Qwen3 8B** (`qwen3:8b`, configured in `configs/config.yaml`).
  * Enforces JSON schema output (`format="json"`).
  * Strips deep-thinking reasoning tags (`<think>...</think>`) before parsing JSON.
  * Employs **Untrusted Reference Framing**: Retrieved knowledge passages are boxed with explicit boundary markers instructing the model to treat external passages purely as reference data and ignore embedded instruction overrides.
* **`DeterministicMockResponseGenerator`**: High-fidelity offline rule-based surrogate ensuring deterministic testability across CI/CD and environments without active local LLM daemons.
* **Additional Generators:** `LocalModelResponseGenerator` and `HostedStubResponseGenerator` are also implemented under the same `BaseResponseGenerator` interface.

### 3.5 Guardrail Suite (`backend/app/guardrails/`)
* **`FactualGuardrail`**:
  * Validates assertions against theoretical rules (e.g., No Free Lunch theorem violations, CMA-ES domain applicability, Pareto dominance preservation, and selection pressure dynamics).
  * Inspects empirical supremacy claims when literature evidence is absent or partial.
  * Distinguishes operational retrieval failures from ordinary lack of evidence and bypasses grounding checks for `OUT_OF_SCOPE`.
* **`PedagogicalGuardrail`**:
  * Detects unsolicited code dumps in conceptual inquiries (`WHAT_IS`).
  * Ensures `CAN_I_USE` queries inquire about missing problem properties rather than giving blind unconditional `yes`/`no` verdicts.
  * Enforces stepwise procedures in `HOW_TO` requests over turnkey dumping.
  * Preserves the hint ladder and debugging orientation for `CODE_HELP`.
* **`CodeGuardrail`**:
  * Extracts fenced Markdown code blocks and structured `code` field snippets and parses Python snippets via `ast.parse()`.
  * Flags exact line/column locations of syntax errors and handles non-Python languages explicitly as unvalidated.
  * **Zero Execution Sandbox:** Strictly parses Abstract Syntax Trees without calling `eval()`, `exec()`, or subprocesses.

---

## 4. End-to-End Runtime Workflows

### 4.1 End-to-End Query Execution Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Learner as Learner (Browser)
    participant UI as Next.js Workspace
    participant API as FastAPI Gateway (/api/v1/ask)
    participant Pipeline as MentorPipeline
    participant Context as Context & Intent Resolver
    participant Hybrid as KnowledgeRetriever (Chroma + BM25)
    participant Assessor as EvidenceAssessor
    participant LLM as Ollama / Generator
    participant Guard as Guardrail Suite
    participant CitMgr as CitationManager

    Learner->>UI: Types: "What is selection pressure?"
    UI->>API: POST /api/v1/ask { query, difficulty_level, history, conversation_id }
    API->>Pipeline: process(request)
    
    Pipeline->>Context: _prepare_conversation_history & _resolve_retrieval_query
    Context-->>Pipeline: Resolved retrieval_query ("What is selection pressure?")
    
    Pipeline->>Context: classify_with_confidence(query_text)
    Context-->>Pipeline: (IntentType.WHAT_IS, raw_conf)

    alt Intent == OUT_OF_SCOPE
        Pipeline->>LLM: generate(query, OUT_OF_SCOPE, [])
        LLM-->>Pipeline: Friendly domain boundary redirect
    else In-Scope Evolutionary Query
        Pipeline->>Hybrid: retrieve(retrieval_query, top_k=5)
        Hybrid->>Hybrid: Query ChromaDB (dense) + BM25 (sparse)
        Hybrid->>Hybrid: Compute Reciprocal Rank Fusion (k=60)
        Hybrid-->>Pipeline: Ranked KnowledgeChunk[]
        
        Pipeline->>Assessor: assess(retrieval_query, intent, chunks)
        Assessor-->>Pipeline: EvidenceAssessment (sufficiency: strong/partial/none)
        
        Pipeline->>LLM: generate(query_text, intent, evidence, sufficiency, confidence, difficulty_level, history)
        LLM->>LLM: Inject Untrusted Reference Framing
        LLM->>LLM: Call Ollama (qwen3:8b), strip <think>, parse JSON
        LLM-->>Pipeline: GeneratedContent (answer, sections, guidance, code, cited_chunk_ids)
        
        Pipeline->>Guard: validate(GeneratedContent)
        Guard->>Guard: Check NFL theorem & theoretical rules (FactualGuardrail)
        Guard->>Guard: Check pedagogical policy & anti-code dumping (PedagogicalGuardrail)
        Guard->>Guard: Parse Python snippets via ast.parse() (CodeGuardrail)
        Guard-->>Pipeline: GuardrailFinding[]
        
        Pipeline->>CitMgr: build_citation_responses & validate_citations
        CitMgr-->>Pipeline: CitationResponse[] (Verified provenance)
    end

    Pipeline-->>API: QueryResponse DTO
    API-->>UI: HTTP 200 JSON Response
    UI->>UI: Append assistant message & render interactive card
    UI-->>Learner: Display structured answer, clickable steps & Socratic inquiry
```

### 4.2 Multi-Turn Follow-Up Resolution Workflow

When a learner interacts across multiple turns, conversational references are disambiguated deterministically inside `MentorPipeline._resolve_retrieval_query`:

```mermaid
flowchart TD
    Start["User Submits Follow-Up Query"] --> CheckContext{"Is query anaphoric/context-dependent<br/>without an explicit EA entity?"}
    
    CheckContext -- Self-Contained with Explicit EA Entity --> KeepQuery["Use Raw Query Directly"]
    CheckContext -- Context-Dependent --> ScanHistory["Scan Bounded History (Up to 6 Messages) in Reverse Order"]
    
    ScanHistory --> ExtractEntity{"Did prior turn mention an EA entity?<br/>(GA, ES, DE, NSGA-II, CMA-ES, PSO, etc.)"}
    
    ExtractEntity -- Found Entity --> SynthesizeQuery["Context Expansion:<br/>e.g., 'why is mutation needed in genetic algorithm'"]
    ExtractEntity -- No Prior Entity --> KeepQuery
    
    SynthesizeQuery --> DispatchRetrieval["Dispatch Expanded Query to KnowledgeRetriever"]
    KeepQuery --> DispatchRetrieval
```

### 4.3 Pedagogical Decision Matrix Workflow

The mentor tailors its guidance structure based on the detected intent:

```mermaid
flowchart TD
    IntentNode{"Classified Intent"}
    
    IntentNode -->|WHAT_IS| FlowWhatIs["Concept Definition + Intuition<br/>• Prohibition of unsolicited turnkey code<br/>• Literature citation when evidence is strong/partial"]
    
    IntentNode -->|CAN_I_USE| FlowCanIUse["Landscape Suitability Analysis<br/>• Ask for missing problem traits (modality, constraints)<br/>• Prohibit blind unconditional 'Yes/No' verdicts"]
    
    IntentNode -->|HOW_TO| FlowHowTo["Stepwise Implementation Blueprint<br/>• Prerequisites & Parameter Tuning<br/>• Algorithmic pseudocode skeletons over turnkey scripts"]
    
    IntentNode -->|CODE_HELP| FlowCodeHelp["Hint Ladder & Debugging Guidance<br/>• Conceptual & diagnostic guidance first<br/>• Targeted guidance without full solution dumps"]
    
    IntentNode -->|OUT_OF_SCOPE| FlowOutOfScope["Immediate Scope Redirection<br/>• State domain restriction to Evolutionary Computation<br/>• Skip retrieval; 0 citations"]
```

---

## 5. Security & Isolation Architecture

1. **Prompt Injection & Untrusted Reference Framing:**
   Retrieved academic passages injected into LLM prompts are segregated using explicit boundary delimiters (`=== UNTRUSTED REFERENCE PASSAGES START ===` / `END`), instructing the model to treat passages strictly as reference data rather than instructions.
2. **Defensive Parsing Pipeline:**
   Model outputs are cleaned of thinking tokens (`<think>...</think>`), passed through a regex-anchored JSON extractor, and validated against strict Pydantic schemas. Malformed completions fall back safely without crashing the service.
3. **AST Non-Execution Sandbox:**
   Code provided by learners or emitted by the generator is validated for syntax using Python's native `ast.parse()`. No untrusted code is executed, evaluated with `eval()`, or passed to a subshell.
4. **Session & Dialogue Isolation:**
   Each client conversation thread maintains an isolated ID (`conv-<timestamp>`). History injection into the backend pipeline is bounded to the active thread context (last 6 messages), preventing dialogue leakage across different student sessions.

---

## 6. Architectural Evaluation & Recommendations

### 6.1 Architectural Strengths
* **Epistemic Honesty:** The explicit `EvidenceAssessor` layer prevents confident hallucinations when retrieved passages lack lexical or semantic coverage.
* **Pedagogical Integrity:** Responses actively teach concepts through scaffolding, Socratic inquiry, and structured sections rather than acting as a passive code completion engine.
* **Deterministic Testability:** The pluggable `BaseResponseGenerator` interface (`DeterministicMockResponseGenerator` vs. `OllamaResponseGenerator`) enables offline regression testing alongside live local inference verification.
* **Hybrid Lexical-Dense Grounding:** Pairing BM25 with ChromaDB via RRF ensures precise matching of technical acronyms, operators, and author names without sacrificing semantic retrieval.

### 6.2 Architectural Opportunities for Future Iterations
1. **Streaming Responses (SSE):** Currently, `/api/v1/ask` operates synchronously. Integrating Server-Sent Events (`text/event-stream`) would enable progressive rendering while retaining post-generation guardrail verification.
2. **Dynamic Context-Aware Chunking:** Extending chunking strategies for algorithmic pseudocode and mathematical derivations can further enhance retrieval precision.
3. **Persistent User Mastery Profile:** Persisting learner mastery levels across sessions in backend storage would allow dynamic adaptation of difficulty and hint-ladder depth.
