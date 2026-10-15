# EvoAcademy — Developer Guide

**Document Version:** 1.0.0  
**Status:** Active Development Standard  
**Languages:** Python 3.12+, TypeScript 5.0+  

---

## 1. Development Environment & Tooling

EvoAcademy enforces strict typing, modular boundaries, and clean separation between knowledge assets, orchestration logic, and presentation components.

### Recommended Tooling:
- **Python Formatter & Linter:** `black`, `flake8`, `mypy`
- **Frontend Linter:** `eslint`, `prettier`
- **Testing:** `pytest` (backend), `vitest` (frontend)

---

## 2. Coding Standards & Conventions

### 2.1 Backend Python Guidelines:
1. **Type Annotations:** Every function signature, method, and module-level constant must have explicit type hints. Use `| None` syntax (Python 3.10+) instead of `Optional`.
2. **Pydantic Validation:** All external data models, API schemas, and configuration structures must use Pydantic v2 `BaseModel` classes.
3. **No Direct Code Execution:** Never use `eval()`, `exec()`, or dynamic code compilation on user input or model output. Use `ast.parse()` for static analysis.
4. **Structured Logging:** Use the centralized logger from `app.core.logging.get_logger(__name__)`. Do not use bare `print()` statements in production modules.
5. **Exception Handling:** Raise specific exceptions derived from `MentorSystemError` (`app.core.exceptions`). Do not suppress unexpected errors silently.

### 2.2 Frontend TypeScript Guidelines:
1. **Strict TypeScript:** `noImplicitAny` and strict null checking are enabled in `frontend/tsconfig.json`. Avoid `any`; define explicit interfaces in `frontend/types/mentor.ts`.
2. **Component Granularity:** Keep components focused and reusable. Shared UI atoms reside in `components/ui/`, chat components in `components/chat/`, response elements in `components/response/`, and sidebar components in `components/sidebar/`.
3. **Controlled Inputs:** Do not bypass React state when managing user queries. Always synchronize input values through controlled props.
4. **Accessibility:** Ensure all interactive elements (`button`, `a`, `textarea`) have appropriate `aria-label` attributes, focus indicators, and keyboard event handlers.

---

## 3. Extending the System

### 3.1 Adding New Literature to the Knowledge Base
To introduce new textbook chapters or research papers into the knowledge corpus:
1. Create a clean Markdown file in the appropriate directory:
   - Textbook chapters: `knowledge_base/textbook/`
   - Research papers: `knowledge_base/papers/`
   - Algorithmic deep dives: `knowledge_base/algorithms/`
2. Ensure the document uses structured Markdown headings (`#`, `##`, `###`).
3. Add a canonical entry to `knowledge_base/metadata/sources.json`:
   ```json
   {
     "source_id": "new_source_2026",
     "title": "Title of the Publication",
     "authors": ["Author One", "Author Two"],
     "year": 2026,
     "source_type": "paper",
     "formatted_citation": "Author, O., & Author, T. (2026). Title of the Publication. GECCO.",
     "base_path": "knowledge_base/papers/new_source.md"
   }
   ```
4. Run the ingestion CLI:
   ```bash
   python scripts/ingest.py
   ```

### 3.2 Extending the Intent Classifier
To support a new pedagogical intent:
1. Add the enum value to `IntentType` in `backend/app/models/query.py`.
2. Register the intent keywords, regex patterns, or rules in `backend/app/router/intent_classifier.py`.
3. Define the corresponding pedagogical policy rules in `backend/app/mentor/generator.py` inside `intent_rules`.
4. Add benchmark examples to `evaluation/datasets/intent_examples.json`.
5. Run intent unit tests:
   ```bash
   $env:PYTHONPATH='backend'; python -m pytest backend/tests/unit/test_intent_classifier.py
   ```

### 3.3 Adding a New Guardrail
To add a post-generation validation step:
1. Create a validator function or class in `backend/app/guardrails/`.
2. Register the guardrail within the `GuardrailPipeline` in `backend/app/mentor/pipeline.py`.
3. Ensure it inspects `GeneratedContent` and adds descriptive warning items to `content.warnings` without throwing unhandled exceptions.
4. Write corresponding unit tests in `backend/tests/unit/test_guardrail_*.py`.

---

## 4. Pre-Commit Verification Checklist

Before staging or committing any code changes:
- [ ] Run backend unit tests: `$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit`
- [ ] Run backend pedagogical tests: `$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit/test_pedagogical_depth.py`
- [ ] Run frontend test suite: `npx --prefix frontend vitest run`
- [ ] Verify `git status` to ensure no generated files, `.env` files, or temporary artifacts are untracked.
