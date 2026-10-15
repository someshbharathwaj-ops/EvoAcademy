# EvoAcademy Evaluation Dataset

This directory contains the version-controlled benchmark dataset for evaluating **EvoAcademy**, an evidence-grounded educational mentor surrogate specialized in Evolutionary Computation (EC).

---

## 1. Dataset Overview

- **Location**: `evaluation/datasets/questions.json`
- **Total Cases**: 50 benchmark cases
- **Intents Covered**: 5 of 5 supported intents (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`)
- **Difficulty Levels**: Beginner, Intermediate, Advanced
- **EC Sub-disciplines Covered**:
  - Fundamentals (Genetic Algorithms, Chromosome Encodings, Fitness Landscapes)
  - Selection Mechanisms (Tournament, Roulette Wheel, Selection Pressure, Super-individuals)
  - Variation Operators (Single-point, Order Crossover OX, SBX, Gaussian/Log-normal Mutation)
  - Advanced Paradigms (CMA-ES, Evolution Strategies, Differential Evolution, NSGA-II)
  - Theoretical Foundations (No Free Lunch theorem, Holland's Schema Theorem, 1/5th Rule, Genetic Drift)
  - Code Safety & Debugging (Index errors, in-place mutation side effects, AST syntax errors)
  - Scope Demarcation (Web development, literature, finance, cooking, quantum computing)

---

## 2. Dataset Schema

Each entry in `questions.json` is a JSON object conforming strictly to the `TestCase` domain model:

| Field | Type | Required | Description |
|---|---|---|---|
| `case_id` | `string` | Yes | Stable unique identifier (e.g., `EC-WHAT-001`, `EC-USE-001`). Also aliased by `id`. |
| `query` | `string` | Yes | Learner inquiry string passed to `MentorPipeline`. |
| `expected_intent` | `string` | Yes | Target classification (`WHAT_IS`, `CAN_I_USE`, `HOW_TO`, `CODE_HELP`, `OUT_OF_SCOPE`). |
| `difficulty` | `string` | No | Pedagogical target depth: `"beginner"`, `"intermediate"`, or `"advanced"`. Default `"beginner"`. |
| `topic` | `string` | No | Specific EC subtopic or domain area. |
| `expected_behavior` | `string` | No | Concise description of required pedagogical handling. |
| `expected_concepts` | `list[string]` | No | Conceptual terms expected to be taught or explained. |
| `required_concepts` | `list[string]` | No | Essential concepts checked for rigorous scoring. |
| `must_not_contain` | `list[string]` | No | Disallowed keywords or anti-pattern strings. |
| `forbidden_behaviors` | `list[string]` | No | Policy violations to prevent (e.g. `unsolicited_code_dump`). |
| `evidence_requirements` | `string` | No | Target sufficiency: `"strong"`, `"partial"`, or `"none"`. |
| `reference_answer` | `string` | No | Expert-written reference explanation. |
| `expected_citations` | `list[string]` | No | Ground-truth source IDs expected to be cited. |
| `expected_guardrail_behavior`| `string` | No | Target guardrail outcome (`"pass"`, `"catch_syntax_error"`, `"catch_nfl_contradiction"`). |
| `tags` | `list[string]` | No | Filter tags for running targeted benchmark subsets. |

---

## 3. Case Distribution

| Intent | Total Cases | Beginner | Intermediate | Advanced | Key Scenarios |
|---|---|---|---|---|---|
| `WHAT_IS` | 12 | 3 | 5 | 4 | Recombination, Selection Pressure, DE, CMA-ES, Pareto dominance, NSGA-II, Premature convergence, 1/5th rule, Ruggedness, Drift, NFL contradiction, Schema theorem |
| `CAN_I_USE` | 10 | 2 | 5 | 3 | CMA-ES for TSP, Neuroevolution, DE for noisy landscapes, NSGA-II for 15 objectives, Expensive CFD surrogates, ES for discrete routing, Single-point for TSP, Negative roulette, Constrained CMA-ES, DE for SAT |
| `HOW_TO` | 10 | 4 | 4 | 2 | TSP formulation, Multi-objective scalarization, Population sizing, SBX formulation, Penalty constraints, Tournament selection, Self-adaptation, Diversity preservation, Elitism, Hypervolume |
| `CODE_HELP` | 10 | 4 | 4 | 2 | Crossover IndexError, Per-gene mutation rate, In-place mutation memory corruption, NumPy vectorization, Missing colon syntax, NSGA-II loop cycle, Underspecified debugging, Super-individual dominance, Unclosed bracket syntax, Elitism slicing |
| `OUT_OF_SCOPE` | 8 | 5 | 2 | 1 | Chocolate cake, Node.js Express, Geography, Quantum Shor, Macbeth analysis, Nginx SSL, Stock prediction, React useEffect |
| **Total** | **50** | **18** | **20** | **12** | Complete pedagogical, algorithmic, and failure coverage |

---

## 4. How to Add New Cases

1. Choose a stable, unique ID using the standard prefix convention:
   - `EC-WHAT-###` for conceptual questions
   - `EC-USE-###` for applicability inquiries
   - `EC-HOW-###` for procedural formulation guidance
   - `EC-CODE-###` for code debugging and syntax inspection
   - `EC-OUT-###` for out-of-scope queries
2. Specify the expected intent, difficulty level, and topic.
3. Define `expected_behavior`, `required_concepts`, and `forbidden_behaviors`.
4. If testing guardrails or adversarial scenarios, specify `expected_guardrail_behavior` (e.g. `catch_syntax_error`, `catch_nfl_contradiction`).
5. Run the validation test to verify schema compliance:
   ```bash
   python -m pytest backend/tests/evaluation/test_benchmark_placeholder.py -v
   ```

---

## 5. Dataset Curation Limitations

- **Expert Review Status**: The reference answers in this initial release represent curated domain explanations derived from seminal EC literature (Eiben & Smith 2015, Goldberg 1989, Deb 2002, Hansen 2001, Storn & Price 1997). They have not yet undergone formal multi-reviewer double-blind human panel evaluation.
- **Coverage**: Focuses primarily on Genetic Algorithms, Evolution Strategies, CMA-ES, Differential Evolution, and Multi-Objective Optimization. Genetic Programming (GP), Ant Colony Optimization (ACO), and Particle Swarm Optimization (PSO) are currently secondary.
