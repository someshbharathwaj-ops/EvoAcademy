# Evolutionary Algorithm Mentor Surrogate - Backend

FastAPI backend service implementing query routing, knowledge retrieval, deterministic evidence sufficiency assessment, pedagogical response generation, guardrail validation, citation provenance validation, and comprehensive offline evaluation benchmarking.

## Architecture & Request Flow (Phase 5)

1. **Request Validation**: Sanitizes and validates non-blank query strings.
2. **Intent Classification**: Deterministic routing into `WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, or `OUT_OF_SCOPE`.
3. **Knowledge Retrieval**: Queries indexed ChromaDB vector store; captures operational exceptions if store is unavailable.
4. **Evidence Sufficiency Assessment**: Deterministically classifies evidence into `strong` ($\ge 0.65$), `partial` ($0.20-0.65$), or `none`.
5. **Mode-Specific Generation**: Pluggable `BaseResponseGenerator` formats pedagogical sections (definitions, intuitions, suitability, pseudocode, hint ladders) without code dumping.
6. **Guardrail Suite Execution**:
   - `FactualGuardrail`: Catches domain contradictions (NFL theorem, CMA-ES continuous spaces, Pareto trade-offs), flags ungrounded empirical supremacy numbers, and distinguishes operational failures.
   - `PedagogicalGuardrail`: Enforces teaching mode contracts, intercepts unsolicited code in `WHAT_IS`, requires problem property inquiries in `CAN_I_USE`, and preserves guided learning in `HOW_TO` and `CODE_HELP`.
   - `CodeGuardrail`: Safely extracts code snippets, performs static Python AST syntax validation via `ast.parse()`, and enforces strict non-execution.
7. **Citation Provenance Validation**: Strictly validates that all returned citations map to verified retrieved chunk IDs, preserving source title, authors, year, section, and relevance score.
8. **Structured API Response**: Emits `QueryResponse` containing validated citations, warnings, evidence sufficiency, and structured guardrail findings.

## Running the Backend

From the repository root:
```bash
python scripts/run_dev.py
```

Or from the `backend/` directory:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API documentation:
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Example API Request

```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is selection pressure in genetic algorithms?"}'
```

## Running Evaluation & Benchmarking (Phase 5 & 6)

Run fast intent classification evaluation:
```bash
python scripts/evaluate.py --intent-only
```

Run the full 50-case benchmark suite with quality gate enforcement:
```bash
python scripts/evaluate.py --quality-gate
```

Run regression comparison against the immutable Phase 5 or Phase 6 baseline:
```bash
python scripts/evaluate.py --baseline evaluation/results/baseline_phase5.json
python scripts/evaluate.py --baseline evaluation/results/baseline_phase6.json
```

Create a new immutable baseline snapshot:
```bash
python scripts/evaluate.py --save-baseline evaluation/results/baseline_phase6.json
```

Filter evaluation by intent, tag, or generator backend:
```bash
python scripts/evaluate.py --intent WHAT_IS --limit 10
python scripts/evaluate.py --tag operators
python scripts/evaluate.py --generator mock
python scripts/evaluate.py --generator local --model-id "Qwen/Qwen2.5-Coder-1.5B-Instruct"
```

## Knowledge Search & Retrieval Evaluation (Phase 7)

Execute hybrid, dense, or BM25 retrieval from CLI:
```bash
python scripts/search_knowledge.py "How does NSGA-II perform non-dominated sorting?" --mode hybrid
python scripts/search_knowledge.py "Rechenberg (1+1)-ES mutation rule" --mode bm25
python scripts/search_knowledge.py "covariance matrix adaptation" --mode dense
```

Rebuild the BM25 sparse index from ChromaDB:
```bash
python scripts/ingest.py --rebuild-bm25
```

Run the retrieval comparative benchmark across Dense, BM25, and Hybrid:
```bash
python scripts/evaluate_retrieval.py
```

## Running Tests

From the repository root:
```bash
python -m pytest backend/tests -v
```

Current test suite: **220 passed, 1 skipped** across unit, pipeline, guardrail, intent, evaluation, and hybrid retrieval tests.

