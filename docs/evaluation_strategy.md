# Evaluation Strategy and Benchmark Metrics

The **Evolutionary Algorithm Mentor Surrogate** requires rigorous evaluation to guarantee pedagogical integrity, factual correctness, and safe, runnable code.

---

## 1. Multi-Dimensional Evaluation Framework

Evaluating the mentor surrogate spans nine primary dimensions:

| Evaluation Metric | Target Objective | Measurement Method |
| :--- | :--- | :--- |
| **Intent Classification Accuracy** | Evaluates whether the user's intent (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`) is accurately identified. | Classification precision, recall, and F1-score against labeled test datasets. |
| **Factual Correctness** | Validates that theoretical statements (theorems, complexity, algorithmic mechanisms) are mathematically accurate. | Fact-checking against authoritative literature chunks. |
| **Grounding Ratio** | Proportion of generated assertions directly traceable to retrieved knowledge chunks. | Entailment / NLI scoring between answer sentences and source chunks. |
| **Citation Correctness** | Verifies that cited papers exist and support the specific assertion made. | Automated DOI/arXiv verification and source chunk citation cross-matching. |
| **Pedagogical Quality** | Checks compliance with mentoring rules (no premature code dumps, structured formulation, intuitive analogies). | Policy rule-matching and rubrics assessing pedagogical structure stages. |
| **Response Relevance** | Assesses how directly and completely the response addresses the user's question without extraneous tangents. | Semantic similarity and key concept coverage against expected concepts. |
| **Code Correctness** | Assesses whether provided pseudocode or Python implementations are syntactically valid and mathematically faithful. | AST parsing, static analysis, unit test execution in an isolated sandbox. |
| **Hallucination Rate** | Tracks occurrences of fabricated algorithms, fake benchmark results, or non-existent citations. | Inverse citation grounding score and known-literature entity checking. |
| **Learning Effectiveness** | Measures learner comprehension and progression across multi-turn interactions. | Long-term tracking via simulated learner agent interactions and feedback. |

---

## 2. Benchmark Dataset Architecture

Benchmark questions are stored under `evaluation/datasets/` in structured JSON format:
- `case_id`: Unique benchmark identifier.
- `query`: Raw question text.
- `expected_intent`: Target IntentType enum.
- `expected_concepts`: Essential concepts that must appear in the answer.
- `must_not_contain`: Forbidden anti-patterns (e.g., raw code dumps for conceptual questions).
- `tags`: Domain taxonomy tags for filtered benchmark slicing.

---

## 3. Evaluation Execution Pipeline

Evaluation runs are triggered via `scripts/evaluate.py`:
1. Loads benchmark datasets from `evaluation/datasets/`.
2. Dispatches test queries through the mentor surrogate.
3. Computes scores across all active `BaseMetric` implementations (`app/evaluation/metrics.py`).
4. Generates an `EvaluationReport` summarizing pass rates, regressions, and failures.
5. Saves timestamped JSON/Markdown reports into `evaluation/reports/`.
