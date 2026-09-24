# Evolutionary Algorithm Mentor Surrogate

> **Status: INITIAL SCAFFOLD**
>
> This repository contains the architectural foundation, interfaces, domain data models, configuration, documentation, and testing harness for the **Evolutionary Algorithm Mentor Surrogate**.
>
> **No AI models, retrieval mechanisms, embeddings, prompt generation, LLM calls, or business logic are implemented yet.** All intelligence and algorithms will be implemented systematically in subsequent phases.

---

## 1. Project Purpose

The **Evolutionary Algorithm Mentor Surrogate** is a research-oriented AI mentoring system specialized in the field of **Evolutionary Computation (EC)**.

Unlike conventional RAG chatbots that mechanically regurgitate documentation or immediately dump unguided code snippets, this system acts as a **true academic and technical mentor**:

1. **Understands Learner Intent**: Differentiates between conceptual questions, applicability queries, and procedural problems.
2. **Grounded in Verified Literature**: Relies exclusively on validated textbooks, peer-reviewed journals (IEEE TEVC, ECJ), conference proceedings (GECCO, CEC, PPSN), and benchmark archives (BBOB/COCO).
3. **Pedagogical Structure**: Enforces disciplined teaching strategies (definition -> intuition -> example for concepts; problem formulation -> representation -> fitness -> operators for procedural guidance).
4. **Resists Code Dumping**: Prioritizes guiding learners through problem formulation and fitness landscape analysis before presenting minimal, targeted code.
5. **Multi-Stage Guardrails**: Subject to factual verification, pedagogical behavior checks, and code safety guardrails before responses are returned.
6. **Provider Agnostic**: Operates independently of any single proprietary model provider or vector database vendor.

---

## 2. Intent Taxonomy

For the initial release, the mentor addresses three foundational question classes:

- **`WHAT_IS`**: Conceptual definitions, mechanisms, theoretical foundations, and intuitive examples.
- **`CAN_I_USE`**: Applicability analysis, fitness landscape suitability (ruggedness, modality, epistasis), constraints, and alternative algorithms.
- **`HOW_TO`**: Step-by-step mentoring on formulating an optimization problem into an evolutionary algorithm (representation, fitness function, selection, variation operators, pseudocode).

### Planned Future Intents
Room has been reserved in the domain models for expanded intent classes:
- `WHY`: Deep theoretical rationale and convergence proof context.
- `COMPARE`: Rigorous comparative analysis across evolutionary paradigms.
- `DEBUG`: Diagnosis of premature convergence, genetic drift, or bloat.
- `RESEARCH`: Ingestion and synthesis of recent conference/journal publications.
- `MATHEMATICAL`: Formal schema theorems, Markov chains, runtime analysis.
- `IMPLEMENTATION`: Idiomatic vectorization, parallelization, and data structures.
- `PAPER_EXPLANATION`: Socratic walkthroughs of seminal literature papers.

---

## 3. Repository Structure

evolutionary-mentor/
├── backend/
│   ├── app/
│   │   ├── api/                        # FastAPI route handlers & schemas
│   │   ├── core/                       # Configuration, logging, domain exceptions
│   │   ├── evaluation/                 # Metrics and benchmark runner
│   │   ├── guardrails/                 # Factual, pedagogical, code verification
│   │   ├── knowledge/                  # Retrieval, vector store, source manager
│   │   ├── llm/                        # Provider-agnostic abstractions & factory
│   │   ├── mentor/                     # Policies (WhatIs, CanIUse, HowTo)
│   │   ├── models/                     # Strongly-typed domain models
│   │   ├── router/                     # Intent classification interface
│   │   └── services/                   # Central orchestration (MentorService)
│   │
│   ├── tests/
│   │   ├── unit/                       # Isolated unit tests
│   │   ├── integration/                # Pipeline integration tests
│   │   └── evaluation/                 # Benchmark schema tests
│   │
│   ├── requirements.txt                # Backend dependencies (FastAPI, Pydantic, etc.)
│   └── pyproject.toml                  # Packaging and pytest configuration
│
├── frontend/
│   ├── app/                            # Next.js App Router (layout, page)
│   ├── components/
│   │   ├── chat/                       # Chat window & message feed
│   │   ├── response/                   # Structured mentor response sections
│   │   ├── citations/                  # Verifiable citation badges
│   │   ├── code/                       # Syntax-highlighted code with copy
│   │   └── ui/                         # Reusable UI primitives
│   ├── lib/                            # API client & utilities
│   ├── hooks/                          # Custom React hooks
│   ├── types/                          # TypeScript API contract interfaces
│   ├── public/                         # Static assets
│   ├── package.json                    # Next.js, React, Tailwind dependencies
│   └── tsconfig.json                   # TypeScript configuration
│
├── knowledge_base/                     # Curated evolutionary computation literature
│   ├── fundamentals/                   # Core principles, terminology
│   ├── algorithms/                     # GA, ES, EP, DE, GP, CMA-ES, PSO, ACO
│   ├── operators/                      # Selection, crossover, mutation, repair
│   ├── optimization/                   # Single, multi-objective, constrained
│   ├── applications/                   # Domain-specific formulations
│   ├── theory/                         # Schema theorem, No Free Lunch, landscapes
│   ├── research/
│   │   ├── papers/                     # Ingested PDF/LaTeX papers
│   │   ├── surveys/                    # State-of-the-art surveys
│   │   └── benchmarks/                 # CEC/BBOB benchmark specs
│   └── metadata/                       # Source catalogs and BibTeX entries
│
├── data/                               # Data storage (excluded from git)
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── prompts/                            # Structured prompt templates
│   ├── system/
│   ├── intent/
│   ├── mentor/
│   ├── guardrails/
│   └── evaluation/
│
├── evaluation/                         # Evaluation artifacts & test sets
│   ├── datasets/                       # Benchmark queries (questions.json)
│   ├── expected_behaviour/             # Ground truth outputs
│   ├── results/                        # Raw evaluation outputs
│   └── reports/                        # Consolidated evaluation reports
│
├── scripts/                            # Operational CLI utilities
│   ├── ingest.py                       # Knowledge ingestion runner (placeholder)
│   ├── evaluate.py                     # Evaluation benchmark runner (placeholder)
│   └── run_dev.py                      # Local development runtime launcher
│
├── docs/                               # Comprehensive specifications
│   ├── architecture.md
│   ├── api_contract.md
│   ├── mentor_behaviour.md
│   ├── question_taxonomy.md
│   ├── knowledge_architecture.md
│   ├── evaluation_strategy.md
│   └── roadmap.md
│
├── notebooks/                          # Research & prototyping notebooks
│   └── README.md
│
├── .env.example                        # Provider-agnostic environment variable template
├── .gitignore                          # Git exclusions for Python, Node, data, caches
├── README.md                           # Project documentation & current status
└── LICENSE                             # MIT License

---

## 4. Components NOT Yet Implemented (Explicit List)

As this is the initial project scaffold, the following components are **intentionally unimplemented**:

- ❌ **No RAG retrieval logic** (vector search, BM25, re-ranking).
- ❌ **No embedding generation or vector database connections**.
- ❌ **No LLM API calls or live model inferences**.
- ❌ **No prompt template rendering**.
- ❌ **No intent classification business logic**.
- ❌ **No mentor response generation or surrogate modeling**.
- ❌ **No guardrail enforcement or code execution sandbox**.
- ❌ **No evaluation metric scoring or automated grading**.
- ❌ **No model training, fine-tuning, or surrogate regression**.
- ❌ **No web crawlers or automatic paper scrapers**.
- ❌ **No web frontend or UI components**.

All classes and functions representing these subsystems contain typed interfaces, docstrings, and `raise NotImplementedError`.

---

## 5. Setup & Development Instructions

### Prerequisites
- Python 3.10+ (tested with Python 3.12)
- Git

### Installation

1. **Clone repository**:
   ```bash
   git clone https://github.com/someshbharathwaj-ops/EvoAcademy.git
   cd EvoAcademy
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv .venv

   # On Windows (PowerShell):
   .venv\Scripts\Activate.ps1

   # On Linux / macOS:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
   *(Note: No real API keys are required for the initial scaffold).*

5. **Run the test suite**:
   ```bash
   pytest
   ```

6. **Execute application entrypoint**:
   ```bash
   python -m app.main
   ```

---

## 6. Development Philosophy

- **Typed & Explicit**: Python type hints and Pydantic models are used across all boundaries.
- **Dependency Injection**: The mentor orchestrator accepts components as parameters, allowing complete mockability in testing.
- **Fail Fast & Safe**: Guardrails protect against factual hallucination and dangerous code execution.
- **Documentation First**: Every phase is specified in `docs/` before implementation begins.

---

## 7. Roadmap Summary

- **Phase 0**: Repository scaffold, contracts, domain models, tests *(Current)*
- **Phase 1**: Question classification & query routing
- **Phase 2**: Knowledge architecture & ingestion pipeline
- **Phase 3**: Mentor engine & pedagogical policies
- **Phase 4**: Factual, pedagogical, and code guardrails
- **Phase 5**: Evaluation benchmarks & metrics
- **Phase 6**: Continuous knowledge updates (GECCO/CEC paper ingestion)
- **Phase 7**: Learner state adaptation & contextual mentoring
- **Phase 8**: Research benchmarking and publication

See [docs/roadmap.md](file:///c:/Users/SOMESH%20BHARATHWAJ/Documents/EvoACADEMY/EvoAcademy/docs/roadmap.md) for full phase specifications.
