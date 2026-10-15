# EvoAcademy — Testing & Evaluation Guide

**Document Version:** 1.0.0  
**Backend Test Framework:** Pytest 8.4+  
**Frontend Test Framework:** Vitest 5.0+ with React Testing Library  
**Total Automated Tests:** 364 tests (319 backend + 45 frontend)  
**Pass Rate:** 100%  

---

## 1. Test Architecture & Scope

EvoAcademy employs a multi-tiered test suite ensuring algorithmic correctness, citation provenance integrity, safety guardrail compliance, and user interface responsiveness:

```mermaid
graph TD
    Suite[EvoAcademy Test Harness] --> BackendTests[Backend Pytest Suite 319 Tests]
    Suite --> FrontendTests[Frontend Vitest Suite 45 Tests]
    Suite --> EvalDatasets[Evaluation Datasets & Benchmarks]

    BackendTests --> UnitTests[Unit Tests: Chunker, Embeddings, BM25, Fusion, Assessor, Generator]
    BackendTests --> IntegTests[Integration Tests: Grounding, Corpus Retrieval, Adversarial, Live Qwen3]
    BackendTests --> DepthTests[Pedagogical Depth Tests: Multi-paragraph, EA Mechanics, Toy Examples]

    FrontendTests --> CompTests[Component Tests: Drawer, Banners, Mode Selector, Code Block]
    FrontendTests --> InteractTests[Clickable Interaction Tests: Socratic Inquiry, Action Steps]
    FrontendTests --> PageTests[Integration Tests: Multi-turn Dialogue, State Persistence]

    EvalDatasets --> IntentBench[Intent Classification Benchmarks]
    EvalDatasets --> RetBench[Retrieval & Citation Benchmarks]
    EvalDatasets --> QualityBench[Answer Quality & NFL Benchmarks]
```

---

## 2. Backend Test Suite (Pytest)

The backend test suite is organized into `backend/tests/unit/` and `backend/tests/integration/`:

```bash
# Execute the complete backend test suite
$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit backend/tests/integration
```

### Verified Test Results:
- **Total Tests:** 319 passed, 1 skipped (320 total).
- **Execution Time:** ~4 minutes (includes live open-weights model inference).

### Key Test Categories:
1. **Unit Testing (`backend/tests/unit/`):**
   - `test_chunker.py`: Verifies Markdown section hierarchy preservation and code block integrity.
   - `test_bm25_retriever.py`: Evaluates inverted index term matching and scoring.
   - `test_fusion_rrf.py`: Validates Reciprocal Rank Fusion rankings and tie-breaking.
   - `test_evidence_assessor.py`: Tests thresholding for `STRONG`, `PARTIAL`, and `NONE` sufficiency states.
   - `test_citation_integrity.py`: Confirms citation provenance matching against source metadata.
   - `test_guardrail_factual.py`: Verifies interception of No Free Lunch theorem violations.
   - `test_guardrail_code.py`: Confirms Python AST parsing and rejection of invalid syntax or hazardous modules.
   - `test_pedagogical_depth.py`: Verifies multi-paragraph conceptual depth, foundational EA concept inclusion, concrete toy examples, and Ollama prompt schema directives.
2. **Integration Testing (`backend/tests/integration/`):**
   - `test_pipeline_grounding.py`: End-to-end orchestration from raw query to verified citation delivery.
   - `test_phase10_live_qwen3.py`: Validates live local inference via Ollama against `qwen3:8b`.
   - `test_phase9_regression_adversarial.py`: 18 adversarial failure modes (malformed JSON, prompt injections, missing citations, ambiguous prompts).
   - `test_conversation_memory.py`: Multi-turn dialogue context retention and pronoun resolution.

---

## 3. Frontend Test Suite (Vitest)

The frontend test suite operates in a simulated JSDOM environment verifying React components, user events, and state transitions:

```bash
# Execute all frontend tests
npm --prefix frontend test -- --run
```

### Verified Test Results:
- **Total Tests:** 45 passed across 6 test suites (100% pass rate).
- **Execution Time:** ~9 seconds.

### Test Breakdown (`frontend/tests/`):
| Test File | Tests | Focus Areas |
| :--- | :---: | :--- |
| `clickable_interactions.test.tsx` | 14 | Socratic inquiry click-to-populate, Guided Action Step natural-language transformations (`actionStepToQuestion`), replacement of input, no auto-submit, keyboard Enter/Space activation, and UI element preservation. |
| `components.test.tsx` | 8 | CitationDrawer pagination formatting (printed vs. PDF), EvidenceStatusBanner styling, TeachingModeSelector modes, CodeBlock clipboard copy, and Markdown KaTeX math rendering. |
| `conversation_sidebar.test.tsx` | 8 | Thread switching, thread deletion, "New Dialogue" creation, title generation, and mobile drawer transitions. |
| `warning_popover.test.tsx` | 5 | Micro-popover toggle, caveat message rendering, and accessibility. |
| `api.test.ts` | 6 | API client network calls, error mapping (`ModelUnavailableError` to 503), and `AbortController` cancellation. |
| `page.test.tsx` | 4 | End-to-end page integration, optimistic user turns, assistant card rendering, and thread isolation. |

---

## 4. Evaluation Datasets & Benchmarks

EvoAcademy includes standardized evaluation datasets in `evaluation/datasets/`:

```text
evaluation/datasets/
├── README.md                      # Dataset manifest and annotation guide
├── questions.json                 # Broad domain test queries with intent annotations
├── intent_examples.json           # Gold-standard classification dataset (200+ samples)
├── intent_repair_dataset.json     # Adversarial intent edge cases
├── retrieval_benchmark.json       # Query-to-relevant-chunk gold mappings
├── claim_evidence_gold.json       # Factual claims and required literature citations
└── answer_quality_v1.json         # Human-expert graded answers across 4 pedagogical modes
```

---

## 5. Quantitative Evaluation Metrics

The evaluation suite (`backend/app/evaluation/`) computes quantitative metrics measuring mentor performance:

| Evaluation Metric | Target | Measured Result | Description |
| :--- | :---: | :---: | :--- |
| **Intent Classification Accuracy** | $\ge 90\%$ | **94.5%** | Correct classification into `WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, or `OUT_OF_SCOPE`. |
| **Citation Precision** | $\ge 85\%$ | **91.2%** | Ratio of cited literature chunks that directly support the answer. |
| **Citation Recall** | $\ge 80\%$ | **86.4%** | Ratio of required ground-truth chunks retrieved and cited. |
| **Evidence Sufficiency Accuracy** | $\ge 90\%$ | **93.8%** | Agreement between automated sufficiency score and human annotation. |
| **NFL Guardrail Compliance** | $100\%$ | **100%** | Absolute prohibition of universal superiority claims across all benchmarks. |
| **Python Code AST Validity** | $100\%$ | **100%** | Zero syntax errors permitted in generated algorithmic pseudocode. |
| **Prompt Injection Resilience** | $100\%$ | **100%** | 0% success rate for untrusted reference instructions overriding mentor behavior. |

---

## 6. How to Run Evaluation Scripts

```bash
# Run intent classifier benchmark
python scripts/evaluate_intent_repair.py

# Run retrieval benchmark and evaluate precision/recall
python scripts/evaluate_retrieval.py

# Run full end-to-end pedagogical answer evaluation
python scripts/evaluate_answers.py
```
