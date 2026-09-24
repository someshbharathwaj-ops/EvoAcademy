# Development Roadmap: Evolutionary Algorithm Mentor Surrogate

This roadmap outlines the planned sequential engineering phases for developing the Evolutionary Algorithm Mentor Surrogate.

---

## Current Status: Phase 0 (Active / Completed)

All later phases (Phases 1 through 8) represent future development cycles. No algorithmic logic, embeddings, or retrieval pipelines have been implemented in Phase 0.

---

## Phase 0: Repository Scaffold & Architectural Contracts
- [x] Establish modular repository structure, configs, and packaging setup.
- [x] Define domain data models (`Query`, `KnowledgeSource`, `KnowledgeChunk`, `MentorResponse`, `LearnerContext`).
- [x] Formalize initial `IntentType` enum (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`).
- [x] Define abstract interfaces and protocol contracts for all core subsystems.
- [x] Establish automated test harness and baseline import/model validation.
- [x] Author comprehensive architectural and pedagogical specifications.

---

## Phase 1: Question Classification & Query Routing
- [ ] Implement `IntentClassifier` utilizing few-shot prompt classification or lightweight embeddings.
- [ ] Build intent confidence thresholding and fallback heuristics.
- [ ] Unit test classification across edge-case evolutionary computing queries.
- [ ] Expand dataset of labeled queries under `evaluation/datasets/`.

---

## Phase 2: Knowledge Architecture & Ingestion Pipeline
- [ ] Implement document loaders for PDFs, LaTeX papers, Markdown, and BibTeX.
- [ ] Build hierarchical chunker respecting mathematical equations and algorithm blocks.
- [ ] Implement `KnowledgeStore` with vector indexing (e.g. pgvector, Qdrant, or Chroma).
- [ ] Implement `KnowledgeRetriever` supporting hybrid search (dense embeddings + BM25).
- [ ] Build `SourceManager` for provenance tracking and `CitationManager` for IEEE/APA citations.
- [ ] Populate initial knowledge base with foundational evolutionary computing literature.

---

## Phase 3: Mentor Engine & Pedagogical Strategy
- [ ] Implement `WhatIsPolicy` (Definition -> Intuition -> Small Example -> Significance).
- [ ] Implement `CanIUsePolicy` (Landscape compatibility -> Why -> Assumptions -> Difficulties -> Alternatives).
- [ ] Implement `HowToPolicy` (Problem formulation -> Representation -> Fitness -> Operators -> Pseudocode).
- [ ] Connect `LLMProvider` abstractions to local/hosted models via `LLMProviderFactory`.
- [ ] Implement `EvolutionaryMentor` orchestrator pipeline.

---

## Phase 4: Guardrail Suite
- [ ] Implement `FactualGuardrail` to detect hallucinated citations and incorrect algorithm theorems.
- [ ] Implement `PedagogicalGuardrail` to detect and intercept premature code dumps.
- [ ] Implement `CodeGuardrail` with AST validation and unsafe execution detection.
- [ ] Build automated remediation workflows when guardrail checks fail.

---

## Phase 5: Comprehensive Evaluation & Benchmarking
- [ ] Implement evaluation metrics in `app/evaluation/metrics.py`.
- [ ] Build automated test runner `scripts/evaluate.py`.
- [ ] Execute baseline benchmarks on curated question sets in `evaluation/datasets/`.
- [ ] Generate detailed evaluation reports in `evaluation/reports/`.

---

## Phase 6: Continuous Knowledge Updates
- [ ] Implement ingestion pipelines for latest conference proceedings (GECCO, IEEE CEC, PPSN).
- [ ] Establish automated paper summary ingestion and citation linking.
- [ ] Support automated knowledge revision and version tracking.

---

## Phase 7: Learner Context & Pedagogical Adaptation
- [ ] Implement dynamic learner state tracking (`LearnerContext`).
- [ ] Adapt explanation depth and analogies based on learner proficiency level.
- [ ] Provide multi-turn conversational follow-up recommendations.

---

## Phase 8: Research Benchmarking & Meta-Evaluation
- [ ] Benchmark surrogate advice against human domain-expert recommendations.
- [ ] Publish empirical findings on pedagogical RAG systems in Evolutionary Computation.
