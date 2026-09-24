"""Factual verification guardrail for Evolutionary Computation assertions.

Future responsibility:
    Detect:
        - Unsupported factual claims.
        - Hallucinated academic citations or nonexistent paper titles.
        - Incorrect evolutionary algorithm definitions or mechanics (e.g., misstated selection probabilities).
        - Unsupported empirical claims regarding benchmark convergence or supremacy.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.models.knowledge import KnowledgeChunk
from app.models.response import MentorResponse


class GuardrailCheckResult(BaseModel):
    """Result of a guardrail safety/policy evaluation.

    Attributes:
        passed: Boolean indicating whether the candidate response cleared the check.
        guardrail_name: Name of the active guardrail evaluator.
        violations: List of specific policy violations detected.
        remediation_suggestions: Advice for regenerating or revising the response.
    """

    passed: bool
    guardrail_name: str
    violations: list[str] = Field(default_factory=list)
    remediation_suggestions: list[str] = Field(default_factory=list)


class BaseGuardrail(ABC):
    """Abstract interface implemented by all response validation guardrails."""

    @abstractmethod
    def validate(
        self,
        candidate_response: MentorResponse,
        evidence: list[KnowledgeChunk],
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluate a candidate response against domain constraints.

        Raises:
            NotImplementedError: Implementation intentionally deferred.
        """
        raise NotImplementedError


class FactualGuardrail(BaseGuardrail):
    """Validates factual grounding and citation veracity of candidate responses.

    Implementation intentionally deferred.
    """

    def __init__(self, strict_mode: bool = False) -> None:
        self.strict_mode = strict_mode

    def validate(
        self,
        candidate_response: MentorResponse,
        evidence: list[KnowledgeChunk],
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluates factual grounding against provided literature chunks.

        TODO: Implement claim extraction and NLI/entailment verification in Phase 4.

        Raises:
            NotImplementedError: Guardrail validation is deferred.
        """
        raise NotImplementedError("FactualGuardrail validation is intentionally deferred to Phase 4.")
