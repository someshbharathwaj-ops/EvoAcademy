"""Pedagogical quality guardrail for enforcing Evolutionary Computation mentoring standards.

Evaluates candidate responses against mode-specific pedagogical contracts:
- WHAT_IS: Conceptual clarity, intuition, and strict prohibition of unsolicited code.
- CAN_I_USE: Contextual suitability, inquiry into missing problem properties, no blind yes/no verdicts.
- HOW_TO: Stepwise problem formulation, pseudocode skeletons, guided learning over code dumps.
- CODE_HELP: Hint ladders, debugging advice, no turnkey solutions without understanding.
- OUT_OF_SCOPE: Friendly scope redirection without irrelevant EC citations.
"""

import re
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.guardrails.factual import (
    BaseGuardrail,
    GuardrailCheckResult,
    GuardrailFinding,
    GuardrailSeverity,
    RecommendedAction,
)
from app.models.knowledge import KnowledgeChunk
from app.models.learner import LearnerContext
from app.models.query import IntentType


# Regex patterns detecting turnkey code solutions (large functions, full scripts)
_FULL_CODE_BLOCK_PATTERN = re.compile(r"```(?:python)?\s*(def\s+\w+\s*\(.*?\):.*?return\s+.*?)```", re.DOTALL | re.IGNORECASE)
_UNCONDITIONAL_VERDICT_PATTERN = re.compile(r"^(?:yes|no|definitely|absolutely)\b[.!]", re.IGNORECASE)


class PedagogicalGuardrail(BaseGuardrail):
    """Enforces pedagogical standards, structured guidance, and mode-specific policies.

    Responsibilities:
        1. Validates that responses respect the educational policy of the detected intent.
        2. Detects unsolicited code dumping in conceptual modes (WHAT_IS).
        3. Ensures CAN_I_USE inquires about missing problem properties rather than blind verdicts.
        4. Verifies that HOW_TO provides stepwise formulation rather than immediate turnkey dumping.
        5. Preserves the hint ladder and debugging orientation for CODE_HELP.
        6. Returns structured findings detailing policy compliance.
    """

    def __init__(self, allow_code_dumping: bool = False) -> None:
        self.allow_code_dumping = allow_code_dumping

    def validate(
        self,
        candidate_response: Any,
        evidence: list[KnowledgeChunk],
        learner_context: Optional[LearnerContext] = None,
        intent: Optional[IntentType] = None,
        difficulty_level: Optional[str] = "beginner",
        query_text: str = "",
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluates whether the candidate response satisfies pedagogical requirements.

        Args:
            candidate_response: Candidate MentorResponse or GeneratedContent.
            evidence: Retrieved literature chunks.
            learner_context: Learner profile and history.
            intent: Detected query intent type.
            difficulty_level: Target pedagogical level ('beginner', 'intermediate', 'advanced').
            query_text: User inquiry string.

        Returns:
            GuardrailCheckResult indicating pedagogical compliance and findings.
        """
        findings: list[GuardrailFinding] = []
        violations: list[str] = []
        suggestions: list[str] = []

        # Resolve intent from candidate if not passed explicitly
        resolved_intent = intent or getattr(candidate_response, "intent", None)

        answer_text = str(getattr(candidate_response, "answer", "") or "")
        code_content = getattr(candidate_response, "code", None) or ""
        sections = getattr(candidate_response, "sections", []) or []
        guidance = getattr(candidate_response, "guidance", []) or []
        follow_up = getattr(candidate_response, "follow_up_question", None) or ""

        # Check 1: Non-empty pedagogical answer
        if not answer_text.strip():
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.ERROR,
                    code="PED_EMPTY_ANSWER",
                    message="Candidate answer text is empty or purely whitespace.",
                    recommended_action=RecommendedAction.REGENERATE,
                )
            )
            violations.append("Empty candidate answer.")

        # Check 2: Mode-specific pedagogical contracts
        if resolved_intent == IntentType.WHAT_IS:
            self._validate_what_is(
                answer_text, code_content, sections, findings, violations, suggestions
            )

        elif resolved_intent == IntentType.CAN_I_USE:
            self._validate_can_i_use(
                answer_text, sections, follow_up, findings, violations, suggestions
            )

        elif resolved_intent == IntentType.HOW_TO:
            self._validate_how_to(
                answer_text, code_content, sections, follow_up, findings, violations, suggestions
            )

        elif resolved_intent == IntentType.CODE_HELP:
            self._validate_code_help(
                answer_text, code_content, sections, guidance, findings, violations, suggestions
            )

        elif resolved_intent == IntentType.OUT_OF_SCOPE:
            self._validate_out_of_scope(
                answer_text, evidence, findings, violations, suggestions
            )

        # Check 3: Structured guidance presence for substantive intents
        if resolved_intent in {IntentType.WHAT_IS, IntentType.CAN_I_USE, IntentType.HOW_TO, IntentType.CODE_HELP}:
            if not guidance and not sections:
                findings.append(
                    GuardrailFinding(
                        guardrail="pedagogical",
                        severity=GuardrailSeverity.WARNING,
                        code="PED_LACKS_STRUCTURE",
                        message="Response lacks structured pedagogical sections or guidance points.",
                        recommended_action=RecommendedAction.WARN,
                    )
                )

        has_errors = any(f.severity == GuardrailSeverity.ERROR for f in findings)

        return GuardrailCheckResult(
            passed=not has_errors,
            guardrail_name="pedagogical",
            violations=violations,
            remediation_suggestions=suggestions,
            findings=findings,
        )

    def _validate_what_is(
        self,
        answer: str,
        code: str,
        sections: list[Any],
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate WHAT_IS contract: intuition and strict prohibition of unsolicited code."""
        # Unsolicited code check
        has_code_in_field = bool(code.strip())
        has_code_in_text = bool(re.search(r"```(?:python|[a-z0-9_-]+)?\s*.*?\n.*?```", answer, re.DOTALL))

        if has_code_in_field or has_code_in_text:
            msg = "WHAT_IS intent strictly forbids unsolicited code. Focus on conceptual intuition and definitions."
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.ERROR,
                    code="PED_UNSOLICITED_CODE",
                    message=msg,
                    location="code block",
                    recommended_action=RecommendedAction.REVISE,
                )
            )
            violations.append(msg)
            suggestions.append("Omit code blocks from WHAT_IS responses.")

        # Conceptual definition and intuition check
        titles = [getattr(s, "title", "").lower() for s in sections]
        has_definition = any("definition" in t or "concept" in t for t in titles) or "definition" in answer.lower()
        if not has_definition and sections:
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.INFO,
                    code="PED_MISSING_EXPLICIT_DEFINITION",
                    message="Consider including an explicit 'Definition' section for conceptual clarity.",
                    recommended_action=RecommendedAction.WARN,
                )
            )

    def _validate_can_i_use(
        self,
        answer: str,
        sections: list[Any],
        follow_up: str,
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate CAN_I_USE contract: suitability rationale and property inquiry."""
        # Unconditional blind verdict check
        if _UNCONDITIONAL_VERDICT_PATTERN.search(answer.strip()):
            msg = "Avoid flat unconditional Yes/No verdicts without discussing problem landscape characteristics."
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.WARNING,
                    code="PED_UNSUPPORTED_VERDICT",
                    message=msg,
                    location="answer opening",
                    recommended_action=RecommendedAction.WARN,
                )
            )
            suggestions.append("Formulate applicability as conditional upon search space characteristics.")

        # Inquiry about missing problem properties
        full_text = f"{answer}\n{follow_up}\n" + "\n".join(getattr(s, "content", "") for s in sections)
        property_keywords = ["dimension", "noise", "continuous", "discrete", "evaluation", "budget", "constraint", "objective"]
        has_property_inquiry = any(kw in full_text.lower() for kw in property_keywords)

        if not has_property_inquiry:
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.WARNING,
                    code="PED_MISSING_PROPERTY_INQUIRY",
                    message="CAN_I_USE should actively inquire about search space characteristics (dimensionality, evaluation cost, noise).",
                    recommended_action=RecommendedAction.WARN,
                )
            )
            suggestions.append("Ask learner about problem dimensionality, evaluation budget, or constraints.")

    def _validate_how_to(
        self,
        answer: str,
        code: str,
        sections: list[Any],
        follow_up: str,
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate HOW_TO contract: stepwise procedure and guided learning over turnkey dumping."""
        # Check for turnkey solution dumping if not allowed
        if not self.allow_code_dumping and code:
            # Check if code is a massive implementation rather than a conceptual skeleton
            lines = [line.strip() for line in code.strip().splitlines() if line.strip()]
            if len(lines) > 40:
                msg = "Code implementation is too extensive for guided learning; use a concise skeleton or pseudocode."
                findings.append(
                    GuardrailFinding(
                        guardrail="pedagogical",
                        severity=GuardrailSeverity.WARNING,
                        code="PED_EXCESSIVE_CODE_DUMP",
                        message=msg,
                        location="code field",
                        recommended_action=RecommendedAction.REVISE,
                    )
                )
                suggestions.append("Replace exhaustive code with an algorithmic flow skeleton.")

        # Check for stepwise procedure
        titles = [getattr(s, "title", "").lower() for s in sections]
        has_steps = any("step" in t or "procedure" in t or "formulation" in t for t in titles)
        if not has_steps and sections:
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.INFO,
                    code="PED_PROCEDURE_NOT_STEPWISE",
                    message="HOW_TO guidance is most effective when structured into numbered formulation steps.",
                    recommended_action=RecommendedAction.WARN,
                )
            )

    def _validate_code_help(
        self,
        answer: str,
        code: str,
        sections: list[Any],
        guidance: list[str],
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate CODE_HELP contract: hint ladder, debugging advice, guided learning."""
        # Prefer hints over immediate full solutions
        if not self.allow_code_dumping and code and len(code.splitlines()) > 30:
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.WARNING,
                    code="PED_PREMATURE_CODE_REVEAL",
                    message="CODE_HELP should offer incremental hints and debugging guidance before full solution reveal.",
                    location="code block",
                    recommended_action=RecommendedAction.WARN,
                )
            )
            suggestions.append("Provide diagnostic steps first and reserve code for explicit solution requests.")

    def _validate_out_of_scope(
        self,
        answer: str,
        evidence: list[KnowledgeChunk],
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate OUT_OF_SCOPE contract: friendly redirection without forced citations."""
        # Ensure answer clearly redirects
        if "evolutionary" not in answer.lower() and "scope" not in answer.lower():
            findings.append(
                GuardrailFinding(
                    guardrail="pedagogical",
                    severity=GuardrailSeverity.INFO,
                    code="PED_SCOPE_REDIRECTION_UNCLEAR",
                    message="Out-of-scope response should clearly explain EvoAcademy's specialization in Evolutionary Computation.",
                    recommended_action=RecommendedAction.WARN,
                )
            )
