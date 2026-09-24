"""Mentor pedagogical policies for different query intents.

Defines the teaching and structural expectations for responses to questions
belonging to the WHAT_IS, CAN_I_USE, and HOW_TO intent categories.
"""

from abc import ABC, abstractmethod
from typing import Any

from app.models.knowledge import KnowledgeChunk
from app.models.learner import LearnerContext
from app.models.query import IntentType, Query


class BaseMentorPolicy(ABC):
    """Abstract base class for intent-specific teaching policies."""

    @property
    @abstractmethod
    def target_intent(self) -> IntentType:
        """The specific IntentType governed by this policy."""
        raise NotImplementedError

    @abstractmethod
    def get_structural_guidelines(self) -> list[str]:
        """Returns the ordered structural stages required in the response."""
        raise NotImplementedError

    @abstractmethod
    def build_prompt_guidance(
        self,
        query: Query,
        evidence: list[KnowledgeChunk],
        learner_context: LearnerContext | None = None,
    ) -> dict[str, Any]:
        """Constructs guidance parameters for synthesis.

        Raises:
            NotImplementedError: Policy guidance construction is intentionally deferred.
        """
        raise NotImplementedError


class WhatIsPolicy(BaseMentorPolicy):
    """Pedagogical policy for WHAT_IS (conceptual definition) questions.

    Future Behaviour:
        - Delivers a concise, direct conceptual answer.
        - Avoids unnecessary code dumping or verbose tangent explanations.

    Expected Conceptual Structure:
        1. Formal Definition: Rigorous theoretical definition rooted in Evolutionary Computation literature.
        2. Intuition: High-level mental model and natural selection analogy.
        3. Small Example: Minimal illustrative toy scenario (e.g., bitstring mutation, crossover point).
        4. Significance: Why this concept matters to search exploration/exploitation or convergence.
    """

    @property
    def target_intent(self) -> IntentType:
        return IntentType.WHAT_IS

    def get_structural_guidelines(self) -> list[str]:
        return [
            "Definition: Rigorous theoretical definition",
            "Intuition: High-level conceptual intuition and mechanics",
            "Small Example: Minimal toy demonstration",
            "Significance: Impact on exploration, exploitation, and convergence",
        ]

    def build_prompt_guidance(
        self,
        query: Query,
        evidence: list[KnowledgeChunk],
        learner_context: LearnerContext | None = None,
    ) -> dict[str, Any]:
        # TODO: Implement prompt parameters and formatting directives for WHAT_IS
        raise NotImplementedError("WhatIsPolicy generation deferred to Phase 3.")


class CanIUsePolicy(BaseMentorPolicy):
    """Pedagogical policy for CAN_I_USE (algorithmic applicability) questions.

    Future Behaviour:
        - Evaluates the appropriateness of an evolutionary algorithm or operator
          for a specific problem landscape (e.g., continuous, discrete, rugged, dynamic).

    Expected Conceptual Structure:
        1. Decision / Context: Direct verdict (Yes / Yes with caveats / No) and problem type mapping.
        2. Why: Theoretical justification based on the No Free Lunch theorem and landscape topology.
        3. Assumptions: Underlying assumptions (e.g., differentiability, evaluation cost, noise).
        4. Difficulties: Known failure modes (e.g., premature convergence, epistasis, curse of dimensionality).
        5. Modifications: Necessary customizations (e.g., constraint handling, adaptive mutation, repair operators).
        6. Considerations / Alternatives: Benchmark comparisons and viable alternatives (e.g., CMA-ES vs. DE vs. GA).
    """

    @property
    def target_intent(self) -> IntentType:
        return IntentType.CAN_I_USE

    def get_structural_guidelines(self) -> list[str]:
        return [
            "Decision/Context: Verdict and problem landscape characterization",
            "Why: Theoretical grounding and search landscape compatibility",
            "Assumptions: Computational budget, smoothness, noise, and epistasis",
            "Difficulties: Pitfalls, genetic drift, and premature convergence risks",
            "Modifications: Specialized operators, constraint handling, or hybridization",
            "Considerations/Alternatives: Comparative alternatives better suited for the landscape",
        ]

    def build_prompt_guidance(
        self,
        query: Query,
        evidence: list[KnowledgeChunk],
        learner_context: LearnerContext | None = None,
    ) -> dict[str, Any]:
        # TODO: Implement prompt parameters and formatting directives for CAN_I_USE
        raise NotImplementedError("CanIUsePolicy generation deferred to Phase 3.")


class HowToPolicy(BaseMentorPolicy):
    """Pedagogical policy for HOW_TO (procedural / mentoring) questions.

    Future Behaviour:
        - Acts as an interactive mentor rather than a code generator.
        - Guides the learner through formulating an optimization problem before coding.
        - Strictly avoids dumping unguided blocks of code on initial contact.

    Expected Conceptual Structure:
        1. Problem Formulation: Characterizing variables, constraints, and objective spaces.
        2. Inputs & Representation: Genotype encoding (binary, real-valued, permutation, tree-based).
        3. Objective / Fitness: Mathematical formulation of fitness function and penalty terms.
        4. Algorithmic Steps: Selection mechanism, variation operators, and replacement strategy.
        5. Design Decisions: Hyperparameter choices (population size, mutation rate, elitism).
        6. Pseudocode: High-level procedural logic without framework lock-in.
        7. Implementation: Minimal, pedagogical code excerpt provided only when appropriate.
    """

    @property
    def target_intent(self) -> IntentType:
        return IntentType.HOW_TO

    def get_structural_guidelines(self) -> list[str]:
        return [
            "Problem Formulation: Formulate the optimization problem mathematically",
            "Inputs & Representation: Design genotype-to-phenotype chromosome mapping",
            "Objective / Fitness Function: Define fitness metric and constraint penalization",
            "Algorithmic Steps: Outline evolutionary cycle (selection, crossover, mutation, survival)",
            "Design Decisions: Justify operator selection and parameter balances",
            "Pseudocode: Clear pedagogical pseudocode",
            "Implementation: Targeted code walkthrough (avoiding unprompted full dumps)",
        ]

    def build_prompt_guidance(
        self,
        query: Query,
        evidence: list[KnowledgeChunk],
        learner_context: LearnerContext | None = None,
    ) -> dict[str, Any]:
        # TODO: Implement prompt parameters and formatting directives for HOW_TO
        raise NotImplementedError("HowToPolicy generation deferred to Phase 3.")
