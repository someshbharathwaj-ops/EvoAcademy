# Development Roadmap: Evolutionary Algorithm Mentor Surrogate

This roadmap outlines the planned sequential engineering phases for developing the Evolutionary Algorithm Mentor Surrogate.

---

## Current Status: Phase 5 (Completed)

Phase 0 (Scaffold & Contracts), Phase 1 (FastAPI Backend Foundation, Deterministic Intent Classifier, & Mock Pipeline), Phase 2 (Knowledge Ingestion, Persistent ChromaDB, & Grounded Retrieval), Phase 3 (Evidence-Grounded Mentor Pipeline Integration), Phase 4 (Multi-Layer Guardrail Suite Implementation), and Phase 5 (Comprehensive Evaluation, Benchmarking, and Model-Readiness Framework) are complete.

---

## Phase 0: Repository Scaffold & Architectural Contracts
- [x] Establish modular repository structure, configs, and packaging setup.
- [x] Define domain data models (`Query`, `KnowledgeSource`, `KnowledgeChunk`, `MentorResponse`, `LearnerContext`).
- [x] Formalize initial `IntentType` enum (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`).
- [x] Define abstract interfaces and protocol contracts for all core subsystems.
- [x] Establish automated test harness and baseline import/model validation.
- [x] Author comprehensive architectural and pedagogical specifications.

---

## Phase 1: Question Classification, Query Routing & FastAPI Foundation
- [x] Build and mount real FastAPI application with `/health` and `/api/v1/ask` endpoints.
- [x] Implement deterministic `IntentClassifier` supporting `WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`.
- [x] Build single `MentorPipeline` returning structured pedagogical mock responses.
- [x] Implement intent confidence thresholding and fallback heuristics.
- [x] Comprehensive test suite covering health, all intent modes, validation rejections, and schemas (74 tests passing).

---

## Phase 2: Knowledge Architecture & Ingestion Pipeline
- [x] Implement Markdown document loader with YAML frontmatter extraction and validation.
- [x] Build hierarchical `MarkdownChunker` respecting mathematical equations and algorithm blocks.
- [x] Implement persistent ChromaDB `KnowledgeStore` with CRUD, deduplication, and content-hash idempotence.
- [x] Implement `KnowledgeRetriever` supporting similarity scoring and configurable top-$k$ / min-score thresholds.
- [x] Implement pluggable CPU-optimized embedding provider (`all-MiniLM-L6-v2`) and deterministic unit-test mock embedder with lazy loading.
- [x] Build `SourceManager` for provenance tracking and `CitationManager` for IEEE/APA/ACM citations.
- [x] Create initial curated markdown corpus covering GA, ES, DE, NSGA-II, and Genetic Operators.
- [x] Provide CLI ingestion (`scripts/ingest.py`) and retrieval smoke-testing (`scripts/search_knowledge.py`) commands.
- [x] Comprehensive unit and integration test suite (100 tests passing).

---

## Phase 3: Evidence-Grounded Mentor Pipeline Integration
- [x] Wire `KnowledgeRetriever` directly into `MentorPipeline` with query normalization and configurable top-$k$ / similarity thresholds.
- [x] Implement deterministic `EvidenceAssessor` supporting `strong`, `partial`, and `none` sufficiency scoring with operational error distinction.
- [x] Strict citation provenance enforcement via `CitationManager`: validate chunk IDs and reject fabricated or ungrounded citations.
- [x] Model-independent generation abstraction (`BaseResponseGenerator`) enabling seamless swapping with fine-tuned/transfer-learned models.
- [x] Mode-specific pedagogical contracts preserved (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`).
- [x] API contract preserved with backward-compatible provenance fields and `evidence_sufficiency` metadata.
- [x] Deterministic mock responses flagged with `is_mock: true` and explicit pedagogical warnings.
- [x] Comprehensive unit and integration test suite (119 passed, 1 skipped).

---

## Phase 4: Guardrail Suite
- [x] Implement `FactualGuardrail` to detect hallucinated citations, NFL theorem contradictions, CMA-ES domain misapplications, and ungrounded empirical supremacy claims.
- [x] Implement `PedagogicalGuardrail` to detect and intercept unsolicited code in `WHAT_IS`, verify property inquiries in `CAN_I_USE`, and maintain guided learning over code dumps.
- [x] Implement `CodeGuardrail` with standard-library AST syntax parsing, multi-block snippet extraction, and strict non-execution.
- [x] Integrate Guardrail Suite into `MentorPipeline` with structured findings (`GuardrailFinding`) and severity-based warning consolidation.
- [x] Comprehensive unit and integration test suite covering all guardrails and pipeline integration (152 passed, 1 skipped).

---

## Phase 5: Comprehensive Evaluation, Benchmarking & Model Readiness
- [x] Implement modular evaluation metrics in `app/evaluation/metrics.py` (intent accuracy, factual correctness, pedagogical alignment, citation grounding, AST code safety).
- [x] Build automated CLI benchmark runner `scripts/evaluate.py` supporting `--dataset`, `--intent`, `--tag`, `--limit`, `--quality-gate`, and `--baseline`.
- [x] Curate 50-case benchmark dataset in `evaluation/datasets/questions.json` across all 5 intents, 3 difficulties, and adversarial/failure conditions.
- [x] Define machine-readable evaluation report schema in `app/models/evaluation.py` saving execution artifacts in `evaluation/results/`.
- [x] Implement regression comparison engine (`compare_runs`) detecting newly failing, newly passing, missing, and new test cases with metric deltas.
- [x] Establish Phase 5 deterministic baseline (`evaluation/results/baseline_phase5.json`) with quality gate enforcement.
- [x] Comprehensive unit and integration test suite (179 passed, 1 skipped).

---

## Phase 6: Intent Classifier Upgrade, Reliable Regression Evaluation & Pluggable Model Integration
- [x] Upgrade `IntentClassifier` with multi-tier semantic regex prioritization, runtime bug symptom detection, and domain relevance filtering.
- [x] Achieve 100% intent classification accuracy and 1.0000 macro-F1 on benchmark (remedying previous 40% `CODE_HELP` and 37.5% `OUT_OF_SCOPE` pass rates).
- [x] Curate versioned intent reference dataset `evaluation/datasets/intent_examples.json` (27 cases) strictly separated from evaluation benchmark.
- [x] Implement dedicated intent evaluation engine in `app/evaluation/intent_evaluator.py` computing precision/recall/F1, $5 \times 5$ confusion matrix, and misclassifications.
- [x] Preserve Phase 5 baseline as immutable snapshot (`evaluation/results/baseline_phase5.json`) and enforce strict regression comparison with case-level tracking.
- [x] Create Phase 6 baseline snapshot (`evaluation/results/baseline_phase6.json`) via explicit `--save-baseline` command.
- [x] Implement pluggable model generator architecture (`BaseResponseGenerator`, `DeterministicMockResponseGenerator`, `LocalModelResponseGenerator`, `HostedStubResponseGenerator`, `get_response_generator`).
- [x] Implement `ModelUnavailableError` with clear actionable diagnostics when local weights or optional runtimes are missing.
- [x] Extend CLI benchmark runner `scripts/evaluate.py` with `--intent-only`, `--save-baseline`, `--generator`, and strict baseline validation.
- [x] Comprehensive test suite (202 passed, 1 skipped).

---

## Phase 7: Hybrid Retrieval: Dense Vector Search + BM25 + Reciprocal Rank Fusion
- [x] Implement EC-aware domain tokenizer `ECBM25Tokenizer` preserving complex acronyms (`(1+1)-ES`, `NSGA-II`, `CMA-ES`, `SPEA2`), operators (`SBX`, `PMX`), benchmark functions (`Rastrigin`, `Ackley`, `OneMax`), and fractional notation (`1/5th`).
- [x] Implement pure-Python serializable `BM25Index` and `BM25Retriever` implementing `BaseRetriever`.
- [x] Implement Reciprocal Rank Fusion (`reciprocal_rank_fusion`) with configurable constant $k=60$, custom weights, and stable tie-breaking (`-rrf_score`, `min_rank`, `chunk_id`).
- [x] Extend `KnowledgeRetriever` to orchestrate `dense`, `bm25`, and `hybrid` retrieval modes with candidate pooling and metadata normalization for `EvidenceAssessor`.
- [x] Add auto-synchronization and store bootstrapping for BM25 indices from ChromaDB.
- [x] Extend ingestion pipeline `scripts/ingest.py` with `--rebuild-bm25` flag and upgrade search CLI `scripts/search_knowledge.py` with `--mode [hybrid|dense|bm25]`.
- [x] Establish diagnostic retrieval benchmark (`evaluation/datasets/retrieval_benchmark.json`) and comparative runner (`scripts/evaluate_retrieval.py`).
- [x] Measure and report Dense vs. BM25 vs. Hybrid retrieval metrics: Hybrid achieves +0.3217 MRR and +0.4000 Recall@1 over pure Dense.
- [x] Comprehensive test suite (220 passed, 1 skipped).

---

## Phase 8: Frontend UI (Next.js 15) & Interactive Mentorship
- [ ] Build responsive Next.js 15 student interface with syntax-highlighted code and citation drawers.
- [ ] Implement dynamic learner state tracking (`LearnerContext`).
- [ ] Adapt explanation depth and analogies based on learner proficiency level.
- [ ] Multi-turn conversational follow-up recommendations.
