# Architecture Overview: Evolutionary Algorithm Mentor Surrogate

## 1. Architectural Philosophy

The **Evolutionary Algorithm Mentor Surrogate** is a specialized, research-grounded AI mentor designed to guide learners, researchers, and engineers through the theory, applicability, and implementation of Evolutionary Computation (EC).

Unlike generic conversational chatbots or conventional RAG systems that simply retrieve chunks and dump unguided code, this system acts as a **pedagogical mentor**. It formulates problems methodically, reasons over fitness landscapes and operator suitability, and grounds every assertion in peer-reviewed literature.

The architecture strictly adheres to three core design tenets:
1. **Decoupled & Modular**: Every core subsystem (routing, knowledge, policies, model providers, guardrails, evaluation) communicates via strongly typed domain models and abstract interfaces. No monolithic "god objects".
2. **Provider & Model Agnostic**: The system does not depend on any single LLM vendor or proprietary embedding service. Providers (local or cloud-hosted) are interchangeable plugins.
3. **Guardrailed & Grounded**: Outputs must survive rigorous multi-stage guardrails (factual grounding, pedagogical intent fidelity, and code execution safety) before reaching the learner.

---

## 2. High-Level Component Topology

```
                  +-----------------------------------+
                  |          Learner Inquiry          |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------------------------+
                  |         Intent Classifier         |
                  |  (WHAT_IS / CAN_I_USE / HOW_TO)   |
                  +-----------------+-----------------+
                                    |
                                    v
     +-------------------------------------------------------------+
     |                 Knowledge & Context Assembly                |
     |  +-------------------------+   +-------------------------+  |
     |  |   Knowledge Retriever   |   |     Learner Context     |  |
     |  | (Dense/Sparse/Reranker) |   | (Level, Past Questions) |  |
     |  +------------+------------+   +------------+------------+  |
     +---------------|-----------------------------|---------------+
                     |                             |
                     +--------------+--------------+
                                    |
                                    v
                  +-----------------------------------+
                  |        Mentor Policy Engine       |
                  |    - WhatIsPolicy                 |
                  |    - CanIUsePolicy                |
                  |    - HowToPolicy                  |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------------------------+
                  |       LLM Provider Backend        |
                  |    (Local Ollama / Hosted API)    |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------------------------+
                  |         Safety Guardrails         |
                  |  1. Factual / Citation Verifier   |
                  |  2. Pedagogical Mentor Verifier   |
                  |  3. Code & Algorithmic Verifier   |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------------------------+
                  |       Verified Mentor Output      |
                  +-----------------------------------+
```

---

## 3. Subsystem Breakdown

### 3.1 Intent Classifier (`app/router/`)
Dissects the learner's query into target pedagogical categories:
- `WHAT_IS`: Conceptual foundations and definitions.
- `CAN_I_USE`: Fitness landscape suitability, operator compatibility, and algorithm selection.
- `HOW_TO`: Step-by-step optimization problem formulation and evolutionary mechanics.

### 3.2 Knowledge Retrieval & Storage (`app/knowledge/`)
Maintains an evolving, authoritative knowledge repository containing textbooks (e.g., Eiben & Smith, Bäck, Goldberg), seminal papers, surveys, and CEC/GECCO benchmark findings.
- **`source_manager.py`**: Tracks provenance, versioning, and verification dates.
- **`retriever.py`**: Coordinates dense vector similarity and keyword search.
- **`citation_manager.py`**: Attaches verifiable attributions to claims.

### 3.3 Mentor Policy Engine (`app/mentor/`)
Determines *how* an answer is taught. Prevents direct solution dumping by forcing structured pedagogical frameworks (intuition, landscape assumptions, problem formulation, and pseudocode).

### 3.4 Language Model Abstraction (`app/llm/`)
Provides standardized interfaces (`BaseLLMProvider`, `BaseEmbeddingProvider`) and a factory pattern (`LLMProviderFactory`) ensuring seamless portability between local open-weights models and hosted APIs.

### 3.5 Guardrail Suite (`app/guardrails/`)
Validates candidate responses before delivery:
- **Factual**: Prevents hallucinated citations and incorrect algorithm theorems.
- **Pedagogical**: Enforces mentoring principles and blocks premature code dumping.
- **Code**: Validates algorithmic syntax and detects dangerous execution constructs.

### 3.6 Evaluation Harness (`app/evaluation/`)
Continuous benchmarking system to measure classification precision, grounding ratio, citation validity, and pedagogical efficacy.
