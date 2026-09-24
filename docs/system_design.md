# System Design: Evolutionary Algorithm Mentor Surrogate

## 1. Core Data Flow & Request Lifecycle

```
[Learner Request: QueryRequest]
              |
              v
[API Router / CLI Entrypoint]
              |
              v
[EvolutionaryMentor Orchestrator]
              |
              +---> 1. IntentClassifier.classify(query) -> IntentType
              |
              +---> 2. KnowledgeRetriever.retrieve(query, top_k) -> list[KnowledgeChunk]
              |
              +---> 3. MentorResponseStrategy.get_policy(intent) -> BaseMentorPolicy
              |
              +---> 4. BaseMentorPolicy.build_prompt_guidance(...) -> Directives
              |
              +---> 5. LLMProvider.generate(messages) -> Candidate MentorResponse
              |
              +---> 6. Guardrail Evaluation:
              |          - FactualGuardrail.validate(...)
              |          - PedagogicalGuardrail.validate(...)
              |          - CodeGuardrail.validate(...)
              |
              v
[Return Verified MentorResponse]
```

---

## 2. Dependency Injection & Decoupling

The mentor surrogate engine explicitly avoids tight coupling to any single component:

```python
# app/mentor/mentor.py architecture
class EvolutionaryMentor(BaseMentorEngine):
    def __init__(
        self,
        router: BaseIntentClassifier,
        retriever: BaseRetriever,
        strategy: BaseResponseStrategy,
        guardrails: list[BaseGuardrail],
        llm_provider: BaseLLMProvider,
    ) -> None:
        self.router = router
        self.retriever = retriever
        self.strategy = strategy
        self.guardrails = guardrails
        self.llm_provider = llm_provider
```

This ensures that:
- Unit tests can mock any component without external API calls or network connections.
- A local LLM (e.g. running via Ollama or vLLM) can be substituted for an API provider by changing configuration alone.
- Retrieval can transition from in-memory testing stores to distributed pgvector clusters without rewriting application logic.

---

## 3. Data Contracts and Shared Models

All communication between modules relies strictly on validated domain models defined in `app/models/`:

| Domain Model | File | Primary Responsibility |
| :--- | :--- | :--- |
| `Query` | `app/models/query.py` | Encapsulates input question, conversation ID, learner state, and timestamp. |
| `IntentType` | `app/models/query.py` | Central enum defining supported question intents (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`). |
| `KnowledgeSource` | `app/models/knowledge.py` | Bibliographic provenance (textbook, paper, survey, DOI, validation timestamp). |
| `KnowledgeChunk` | `app/models/knowledge.py` | Granular indexed passage with metadata and topic tags. |
| `Citation` | `app/models/knowledge.py` | Attribution linking answer assertions to specific source chunks. |
| `MentorResponse` | `app/models/response.py` | Output schema containing answer, explanation, guidance steps, citations, and warnings. |
| `LearnerContext` | `app/models/learner.py` | Tracks learner familiarity, previous queries, and skill progression. |
| `TestCase` / `EvaluationReport` | `app/models/evaluation.py` | Benchmark test case definitions and consolidated evaluation reporting. |

---

## 4. Configuration and Environment Strategy

Configuration is layered hierarchically:
1. **Defaults**: Hardcoded safe fallbacks in Pydantic schema (`app/core/config.py`).
2. **Configuration File**: Structured defaults in `configs/config.yaml`.
3. **Environment Overrides**: Secret keys and environment-specific endpoints in `.env` (derived from `.env.example`).
