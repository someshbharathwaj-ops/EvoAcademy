# Question Taxonomy: Evolutionary Algorithm Mentor

This document formalizes the question classification taxonomy used by the **IntentClassifier** to route learner inquiries.

---

## 1. Initial Supported Intents (Phase 1)

### 1.1 `WHAT_IS` (Conceptual Foundations)
- **Goal**: Provide a clean, direct definition and conceptual grounding of an evolutionary concept.
- **Scope**: Definitions, mechanisms, operators, and parameters.
- **Example Queries**:
  - *"What is tournament selection in genetic algorithms?"*
  - *"What is the difference between genotype and phenotype?"*
  - *"What does premature convergence mean?"*
  - *"What is a Pareto front in multi-objective optimization?"*

### 1.2 `CAN_I_USE` (Algorithmic Applicability & Constraints)
- **Goal**: Evaluate the feasibility, advantages, and limitations of applying a specific algorithm, operator, or representation to a given problem.
- **Scope**: Fitness landscape characteristics (ruggedness, multi-modality, noise, dimensionality, constraints, continuous vs. discrete).
- **Example Queries**:
  - *"Can I use CMA-ES to optimize a discrete combinatorial routing problem?"*
  - *"Can I use genetic algorithms if my objective function takes 10 minutes per evaluation?"*
  - *"Can Differential Evolution handle highly non-linear equality constraints directly?"*

### 1.3 `HOW_TO` (Pedagogical Problem Formulation & Mentoring)
- **Goal**: Guide the learner step-by-step through formulating their problem into the evolutionary paradigm without immediately dumping full code.
- **Scope**: Chromosome representation, fitness design, constraint penalties, operator choices, parameter tuning, and pseudocode.
- **Example Queries**:
  - *"How do I formulate the Traveling Salesperson Problem for an evolutionary algorithm?"*
  - *"How do I design a crossover operator for schedule timetabling with room constraints?"*
  - *"How should I implement multi-objective optimization for structural engineering weight vs. deflection?"*

---

## 2. Planned Future Taxonomy (Phases 6–8)

The system is designed to expand to the following specialized intents:

| Intent Category | Primary Purpose | Example Query |
| :--- | :--- | :--- |
| `WHY` | Theoretical rationale, convergence behavior, schema theorem proofs. | *"Why does standard single-point crossover disrupt building blocks in non-contiguous representations?"* |
| `COMPARE` | Rigorous comparative analysis between algorithms or operators. | *"Compare NSGA-II vs. SPEA2 vs. MOEA/D on many-objective benchmark problems."* |
| `DEBUG` | Diagnosing optimization failures, stagnation, genetic drift, or bloat. | *"My genetic programming tree depth keeps growing but fitness plateaus. How do I fix this?"* |
| `RESEARCH` | Exploring state-of-the-art developments and recent GECCO/CEC papers. | *"What are the latest advances in surrogate-assisted evolutionary optimization?"* |
| `MATHEMATICAL` | Formal derivations, Markov chain models, runtime complexity. | *"Derive the expected runtime of (1+1) EA on the OneMax problem."* |
| `IMPLEMENTATION` | Idiomatic vectorization, GPU acceleration, and efficient data structures. | *"How can I vectorize population fitness evaluations using NumPy or JAX?"* |
| `PAPER_EXPLANATION` | Socratic walkthrough of a seminal literature paper or theorem. | *"Walk me through the main theorem and proof in Hansen's CMA-ES 2001 paper."* |
