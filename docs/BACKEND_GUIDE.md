# EvoAcademy — Backend Engineering Guide

**Document Version:** 1.0.0  
**Backend Framework:** FastAPI 0.115+ / Uvicorn  
**Python Runtime:** Python 3.12+  
**Directory Root:** `backend/`  

---

## 1. Directory Structure & Module Organization

The backend follows clean architectural boundaries, separating domain models, retrieval infrastructure, pedagogical policies, and API delivery:

```text
backend/
├── app/
│   ├── api/                     # HTTP API layer
│   │   ├── routes.py            # FastAPI endpoints (/ask, /health, /feedback)
│   │   └── schemas.py           # Endpoint-level request/response models
│   ├── core/                    # Core configuration, logging, and exceptions
│   │   ├── config.py            # Typed Pydantic configuration loader
│   │   ├── exceptions.py        # Domain exception taxonomy
│   │   └── logging.py           # Structured JSON/console logging setup
│   ├── evaluation/              # Evaluation harness & benchmark metrics
│   │   ├── answer_evaluator.py  # Pedagogical and grounded answer scoring
│   │   ├── benchmark.py         # Evaluation suite runner
│   │   ├── evaluator.py         # Intent and citation evaluator
│   │   └── metrics.py           # Metric calculation (Precision, Recall, F1)
│   ├── guardrails/              # Post-generation validation interceptors
│   │   ├── code.py              # Python AST syntax & safety validator
│   │   ├── factual.py           # No Free Lunch & factual claim checker
│   │   └── pedagogical.py       # Code-dumping & pedagogical mode enforcement
│   ├── knowledge/               # Knowledge management & retrieval
│   │   ├── bm25.py              # Sparse lexical index (BM25Okapi)
│   │   ├── chunker.py           # Markdown chunker with header tracking
│   │   ├── citation_manager.py  # Literature citation formatting & verification
│   │   ├── evidence_assessor.py # Sufficiency scoring (STRONG, PARTIAL, NONE)
│   │   ├── fusion.py            # Reciprocal Rank Fusion (RRF) algorithm
│   │   ├── knowledge_store.py   # ChromaDB vector store wrapper
│   │   ├── retriever.py         # Dense, sparse, and hybrid search interfaces
│   │   └── source_manager.py    # Source metadata tracking & provenance
│   ├── llm/                     # Embedding & model provider abstractions
│   │   └── provider.py          # Sentence-transformers and mock embedders
│   ├── mentor/                  # Orchestration and generation engines
│   │   ├── generator.py         # Pluggable generators (Ollama & Mock Baseline)
│   │   ├── mentor.py            # Mentor state and session helpers
│   │   └── pipeline.py          # MentorOrchestrator pipeline coordinator
│   ├── models/                  # Shared domain entities
│   │   ├── evaluation.py        # Evaluation result schemas
│   │   ├── knowledge.py         # KnowledgeChunk and Source schemas
│   │   ├── query.py             # Learner query, IntentType, History DTOs
│   │   └── response.py          # MentorResponse, Citations, Sections DTOs
│   ├── router/                  # Intent classification & routing
│   │   └── intent_classifier.py # Multi-turn intent classifier
│   ├── services/                # Application services
│   │   └── mentor_service.py    # Singleton service wrapper for FastAPI
│   └── main.py                  # FastAPI application entry point
├── tests/                       # Complete Pytest test suite (319 tests)
│   ├── integration/             # End-to-end and live model tests
│   └── unit/                    # Fast isolated unit tests
└── requirements.txt             # Locked Python dependencies
```

---

## 2. FastAPI Endpoints & API Contracts

All endpoints are mounted under the `/api/v1` namespace in `backend/app/api/routes.py`.

### 2.1 Query Mentor Endpoint: `POST /api/v1/ask`

Accepts a learner question, optional target difficulty level, and prior dialogue history, executing the full retrieval-generation-guardrail pipeline.

- **Request Schema (`MentorQueryRequest`):**
  ```json
  {
    "query": "What is selection pressure in genetic algorithms?",
    "difficulty_level": "intermediate",
    "conversation_id": "conv-1729000000",
    "history": [
      {
        "role": "user",
        "content": "Can you explain genetic algorithms?"
      },
      {
        "role": "assistant",
        "content": "Genetic algorithms are population-based stochastic search heuristics..."
      }
    ]
  }
  ```

- **Response Schema (`MentorResponse`):**
  ```json
  {
    "response_id": "resp-1729000001",
    "query_id": "qry-1729000000",
    "intent": "WHAT_IS",
    "confidence": 0.95,
    "answer": "Selection pressure dictates the degree to which higher-fitness candidate solutions are favored...",
    "sections": [
      {
        "title": "Formal Definition",
        "content": "The selective advantage driving the propagation of high-fitness schemata..."
      },
      {
        "title": "Pedagogical Intuition",
        "content": "Analogous to environmental hostility in biological evolution..."
      }
    ],
    "guidance": [
      "Experiment with tournament size to observe shifts between exploration and exploitation.",
      "Monitor population diversity metrics to detect premature convergence."
    ],
    "code": null,
    "warnings": [],
    "evidence_sufficiency": "strong",
    "follow_up_question": "How does tournament selection pressure compare to roulette wheel selection?",
    "citations": [
      {
        "source_id": "eiben_smith_2015_ch03",
        "title": "Introduction to Evolutionary Computing",
        "authors": ["A.E. Eiben", "J.E. Smith"],
        "year": 2015,
        "source_type": "textbook",
        "formatted_citation": "Eiben, A. E., & Smith, J. E. (2015). Introduction to Evolutionary Computing. Springer.",
        "confidence": 0.98,
        "chunk_id": "eiben_smith_ch03_0012",
        "section": "Chapter 3: Selection Mechanisms",
        "relevant_text": "Selection pressure represents the driving force in evolutionary algorithms...",
        "page_start_printed": 38,
        "page_end_printed": 41,
        "page_start_pdf": 58,
        "page_end_pdf": 61
      }
    ],
    "is_mock": false
  }
  ```

### 2.2 Health Telemetry Endpoint: `GET /api/v1/health`
Monitors backend service status, version, and active environment.
- **Response:**
  ```json
  {
    "status": "ok",
    "service": "Evolutionary Algorithm Mentor Surrogate",
    "version": "0.1.0",
    "environment": "development"
  }
  ```

### 2.3 Learner Feedback Endpoint: `POST /api/v1/feedback`
Captures learner helpfulness ratings (thumbs up/down) for continuous pedagogical refinement.
- **Request:**
  ```json
  {
    "query_id": "qry-1729000000",
    "helpful": true,
    "rating": 5,
    "comments": "Clear explanation of tournament selection.",
    "conversation_id": "conv-1729000000"
  }
  ```

---

## 3. The Orchestration Pipeline (`app/mentor/pipeline.py`)

The `MentorOrchestrator` coordinates the end-to-end execution lifecycle:

```mermaid
graph TD
    Query[Incoming Learner Query] --> Router[Intent Classifier]
    Router --> CheckScope{Is Query In-Scope?}

    CheckScope -- No --> OutOfScope[Generate Out-Of-Scope Polite Boundary]
    CheckScope -- Yes --> Retrieve[Hybrid Dense-Sparse Retrieval]

    Retrieve --> ChromaDense[ChromaDB Dense Top-K]
    Retrieve --> BM25Sparse[BM25 Lexical Top-K]
    ChromaDense --> RRF[Reciprocal Rank Fusion k=60]
    BM25Sparse --> RRF

    RRF --> Assessor[Evidence Sufficiency Assessor]
    Assessor --> EvidenceScore{Sufficiency Level}
    EvidenceScore -->|STRONG| GenStrong[Full Grounded Generation]
    EvidenceScore -->|PARTIAL| GenPartial[Grounded Generation + Limitation Warning]
    EvidenceScore -->|NONE| GenNone[Ungrounded Caveat Warning]

    GenStrong --> Generator[Ollama / Mock Generator]
    GenPartial --> Generator
    GenNone --> Generator

    Generator --> Guardrails[Guardrail Validation Pipeline]
    Guardrails --> G1[No Free Lunch Factuality Check]
    Guardrails --> G2[Python AST Syntax Validator]
    Guardrails --> G3[Citation Integrity Provenance Verifier]

    G1 --> Formatter[Response Formatter & Citation Builder]
    G2 --> Formatter
    G3 --> Formatter
    OutOfScope --> Formatter
    Formatter --> Response[MentorResponse DTO]
```

### Key Execution Stages:
1. **Multi-Turn Intent Classification:** `RuleBasedIntentClassifier` evaluates the latest query text in conjunction with prior dialogue turns. If the learner asks a contextual follow-up (e.g., *"How do I fix it?"* following a convergence query), the classifier detects `CODE_HELP`.
2. **Hybrid Retrieval:** Chunks are fetched concurrently from ChromaDB (dense cosine similarity on `all-MiniLM-L6-v2` embeddings) and the BM25 index (exact term matches on terms like *NSGA-II*, *CMA-ES*, *1/5th rule*).
3. **Evidence Sufficiency Scoring:** Evaluates chunk relevance against the query using a combination of lexical overlap and dense distance.
4. **Prompt Synthesis & Generation:** Injects untrusted reference passages, formats JSON schema rules, and invokes `OllamaResponseGenerator`.
5. **Guardrail Interception:** Post-processes the output to detect forbidden claims (e.g., claiming an algorithm solves all problems universally), validates any embedded code blocks, and verifies citation chunk IDs.

---

## 4. Pluggable Generator Architecture (`app/mentor/generator.py`)

EvoAcademy defines a base interface (`BaseResponseGenerator`) allowing runtime substitution between providers:

```python
class BaseResponseGenerator(ABC):
    @abstractmethod
    def generate(
        self,
        query_text: str,
        intent: IntentType,
        evidence: list[KnowledgeChunk],
        sufficiency: EvidenceSufficiency,
        history: list[ChatMessageInput] | None = None,
        difficulty_level: str = "beginner",
    ) -> GeneratedContent:
        pass
```

### Implemented Generators:
1. **`OllamaResponseGenerator` (Default for Production):**
   - Connects to `http://127.0.0.1:11434/api/generate`.
   - Targets the `qwen3:8b` model.
   - Enforces `format: "json"` with structured response fields (`answer`, `sections`, `guidance`, `code`, `warnings`, `follow_up_question`, `cited_chunk_ids`).
   - Automatically strips DeepSeek/Qwen3 thinking tokens (`<think>...</think>`).
   - Employs bounded retries with exponential backoff on transient errors.
2. **`DeterministicMockResponseGenerator` (Baseline & Testing):**
   - Provides fully deterministic, high-depth pedagogical responses without requiring GPU or active Ollama daemons.
   - Used for continuous integration, regression testing, and instant development fallback.

---

## 5. Guardrail Pipeline (`app/guardrails/`)

The guardrail pipeline ensures that responses comply with scientific integrity and security standards:

1. **`FactualNFLGuardrail` (`guardrails/factual.py`):**
   - Scans generated answers for violations of the **No Free Lunch (NFL) Theorem** (e.g., phrases asserting that an evolutionary algorithm is "universally best for all problems" or "always outperforms other optimizers").
   - Flags unconditional verdicts with active warning caveats.
2. **`CodeSyntaxGuardrail` (`guardrails/code.py`):**
   - Extracts all Python code blocks (fenced by ` ```python ... ``` `).
   - Parses each block using `ast.parse()`. If syntax errors exist (unbalanced brackets, invalid indentation), the code is intercepted and stripped or flagged.
   - Disallows dangerous imports (e.g., `os.system`, `subprocess`, `eval`).
3. **`CitationProvenanceGuardrail` (`guardrails/pedagogical.py`):**
   - Cross-checks every `cited_chunk_ids` entry returned by the model against the list of chunks actually provided in the evidence prompt.
   - Prevents hallucinated citation keys or nonexistent source IDs.

---

## 6. Error Handling & Operational Resilience

The backend implements granular domain exceptions mapped to appropriate HTTP status codes:

| Exception Class | Base Error | HTTP Status | Description |
| :--- | :--- | :---: | :--- |
| `ModelUnavailableError` | `MentorSystemError` | 503 | Raised when the Ollama daemon is offline or the target model (`qwen3:8b`) is not pulled. |
| `RetrievalError` | `MentorSystemError` | 500 | Raised if ChromaDB or the BM25 index cannot be read. |
| `EvidenceAssessmentError` | `MentorSystemError` | 500 | Raised on invalid sufficiency threshold evaluation. |
| `RequestValidationError` | `FastAPI Exception` | 422 | Handled with human-readable error messages pointing to invalid request fields. |
| `IntentClassificationError`| `MentorSystemError` | 400 | Raised when a query cannot be processed. |
