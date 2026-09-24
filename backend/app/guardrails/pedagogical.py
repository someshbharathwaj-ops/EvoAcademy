"""Pedagogical guardrail for enforcing mentoring behavior.

Future responsibility:
    Check:
        - Response matches detected intent structure.
        - Appropriate pedagogical depth for learner level.
        - Mentor behavior (socratic prompting and problem formulation rather than pure solution answering).
        - Excessive direct solutions or unsolicited code dumps.
        - Missing conceptual reasoning, intuition, or theoretical context.
"""

from typing import Any

from app.guardrails.factual import BaseGuardrail, GuardrailCheckResult
from app.models.knowledge import KnowledgeChunk
from app.models.learner import LearnerContext
from app.models.response import MentorResponse


class PedagogicalGuardrail(BaseGuardrail):
    """Enforces pedagogical standards and prevents premature code dumps.

    Implementation intentionally deferred.
    """

    def __init__(self, allow_code_dumping: bool = False) -> None:
        self.allow_code_dumping = allow_code_dumping

    def validate(
        self,
        candidate_response: MentorResponse,
        evidence: list[KnowledgeChunk],
        learner_context: LearnerContext | None = None,
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluates whether the response behaves as a true mentor.

        TODO: Implement pedagogical heuristics and intent-structure checks in Phase 4.

        Raises:
            NotImplementedError: Pedagogical guardrail validation is deferred.
        """
        raise NotImplementedError(
            "PedagogicalGuardrail validation is intentionally deferred to Phase 4."
        )
