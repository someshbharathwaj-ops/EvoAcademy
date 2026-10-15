"""Factual verification guardrail for Evolutionary Computation assertions.

Inspects generated claims against evidence retrieved for the current query,
detects explicit theoretical and algorithmic contradictions, flags unsupported
empirical claims when evidence is absent, and preserves uncertainty.
"""

from abc import ABC, abstractmethod
from enum import Enum
import re
from typing import Any, Optional, Union
from pydantic import BaseModel, Field

from app.knowledge.evidence_assessor import EvidenceSufficiency
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType
from app.models.response import MentorResponse


class GuardrailSeverity(str, Enum):
    """Severity classification for guardrail findings."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class RecommendedAction(str, Enum):
    """Recommended remediation for detected guardrail issues."""

    ALLOW = "allow"
    WARN = "warn"
    REVISE = "revise"
    REGENERATE = "regenerate"


class GuardrailFinding(BaseModel):
    """Structured record of a single guardrail finding or violation.

    Attributes:
        guardrail: Name of the guardrail module producing this finding.
        severity: Classification ('info', 'warning', 'error').
        code: Stable machine-readable identifier (e.g., 'FACT_CONTRADICTION').
        message: Concise human-readable explanation of the finding.
        location: Optional location descriptor (section title, claim, or line number).
        recommended_action: Suggested pipeline action ('allow', 'warn', 'revise', 'regenerate').
    """

    guardrail: str
    severity: GuardrailSeverity
    code: str
    message: str
    location: Optional[str] = None
    recommended_action: RecommendedAction = RecommendedAction.WARN


class GuardrailCheckResult(BaseModel):
    """Result of a guardrail safety and policy evaluation.

    Attributes:
        passed: Boolean indicating whether candidate response cleared critical errors.
        guardrail_name: Name of the active guardrail evaluator.
        violations: List of specific policy violations detected.
        remediation_suggestions: Advice for revising or regenerating the response.
        findings: Structured findings detailing severity, codes, and locations.
    """

    passed: bool
    guardrail_name: str
    violations: list[str] = Field(default_factory=list)
    remediation_suggestions: list[str] = Field(default_factory=list)
    findings: list[GuardrailFinding] = Field(default_factory=list)


class BaseGuardrail(ABC):
    """Abstract interface implemented by all response validation guardrails."""

    @abstractmethod
    def validate(
        self,
        candidate_response: Any,
        evidence: list[KnowledgeChunk],
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluate a candidate response against domain constraints.

        Raises:
            NotImplementedError: Concrete guardrails must implement this method.
        """
        raise NotImplementedError("Guardrail subclasses must implement validate()")


# Deterministic Evolutionary Computation domain contradictions
_CONTRADICTION_RULES: list[dict[str, Any]] = [
    {
        "code": "FACT_CONTRADICTION_NFL",
        "description": "Contradicts the No Free Lunch (NFL) theorem by asserting universal superiority.",
        "patterns": [
            re.compile(r"\b(?:universally superior|universally best|always outperforms all|best algorithm for all problems)\b", re.IGNORECASE),
            re.compile(r"\b(?:superior to all other algorithms across all domains|optimal for every problem)\b", re.IGNORECASE),
        ],
        "message": "Violation of No Free Lunch theorem: No evolutionary algorithm universally outperforms all others across all problem classes.",
    },
    {
        "code": "FACT_CONTRADICTION_CMA_ES_DOMAIN",
        "description": "Contradicts CMA-ES mathematical foundation by claiming it is designed for discrete/combinatorial spaces.",
        "patterns": [
            re.compile(r"\b(?:cma-es is (?:designed|ideal|best) for (?:discrete|combinatorial|permutation|boolean))\b", re.IGNORECASE),
            re.compile(r"\b(?:cma-es solves the traveling salesperson problem directly)\b", re.IGNORECASE),
        ],
        "message": "Domain contradiction: CMA-ES is fundamentally formulated for continuous continuous-variable optimization, not discrete combinatorial spaces.",
    },
    {
        "code": "FACT_CONTRADICTION_PARETO_SCALARIZATION",
        "description": "Contradicts Pareto multi-objective definition by claiming Pareto dominance removes trade-offs or collapses to a single scalar without preferences.",
        "patterns": [
            re.compile(r"\b(?:pareto dominance (?:eliminates|removes) all trade-offs)\b", re.IGNORECASE),
            re.compile(r"\b(?:nsga-ii transforms multi-objective into a single scalar fitness)\b", re.IGNORECASE),
        ],
        "message": "Multi-objective contradiction: Pareto dominance preserves conflicting trade-offs rather than collapsing them to a single scalar.",
    },
    {
        "code": "FACT_CONTRADICTION_SELECTION_PRESSURE",
        "description": "Contradicts selection mechanics by claiming selection pressure has no impact on convergence velocity or diversity.",
        "patterns": [
            re.compile(r"\b(?:selection pressure has no (?:effect|impact) on (?:convergence|diversity))\b", re.IGNORECASE),
        ],
        "message": "Algorithmic contradiction: Selection pressure directly governs convergence velocity and population diversity maintenance.",
    },
]

# Patterns indicating ungrounded empirical supremacy claims when no literature is retrieved
_EMPIRICAL_SUPREMACY_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b(?:proven to achieve \d+% higher fitness|outperforms by \d+%|empirically validated to converge \d+x faster)\b", re.IGNORECASE),
    re.compile(r"\b(?:benchmark results demonstrate absolute superiority|proven state-of-the-art on all benchmarks)\b", re.IGNORECASE),
]


class FactualGuardrail(BaseGuardrail):
    """Validates factual grounding and theoretical consistency of candidate responses.

    Responsibilities:
        1. Evaluates response against deterministic Evolutionary Computation theoretical rules
           (e.g., No Free Lunch theorem, CMA-ES domain applicability, Pareto trade-offs).
        2. Inspects empirical claims when literature evidence is absent or partial.
        3. Distinguishes operational retrieval failures from ordinary lack of evidence.
        4. Bypasses evidence grounding checks safely for OUT_OF_SCOPE queries.
        5. Reports structured findings with severity, codes, and actionable recommendations.
    """

    def __init__(self, strict_mode: bool = False) -> None:
        self.strict_mode = strict_mode

    def validate(
        self,
        candidate_response: Any,
        evidence: list[KnowledgeChunk],
        query_text: str = "",
        intent: Optional[IntentType] = None,
        sufficiency: Optional[EvidenceSufficiency] = None,
        operational_error: Optional[str] = None,
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Evaluates factual grounding against provided literature chunks and domain rules.

        Args:
            candidate_response: Candidate MentorResponse or GeneratedContent.
            evidence: List of retrieved KnowledgeChunk instances.
            query_text: User inquiry string.
            intent: Detected inquiry IntentType.
            sufficiency: Assessed EvidenceSufficiency rating.
            operational_error: Error string if retrieval suffered an infrastructure failure.

        Returns:
            GuardrailCheckResult containing structured findings and pass/fail status.
        """
        findings: list[GuardrailFinding] = []
        violations: list[str] = []
        suggestions: list[str] = []

        # Extract text content from candidate response
        answer_text, sections_text = self._extract_text(candidate_response)
        full_text = f"{answer_text}\n{sections_text}"

        # 1. OUT_OF_SCOPE bypass
        if intent == IntentType.OUT_OF_SCOPE:
            return GuardrailCheckResult(
                passed=True,
                guardrail_name="factual",
                violations=[],
                remediation_suggestions=[],
                findings=[
                    GuardrailFinding(
                        guardrail="factual",
                        severity=GuardrailSeverity.INFO,
                        code="FACT_OUT_OF_SCOPE_BYPASS",
                        message="Out-of-scope inquiry; literature grounding checks bypassed.",
                        recommended_action=RecommendedAction.ALLOW,
                    )
                ],
            )

        # 2. Check for explicit theoretical and algorithmic contradictions
        for rule in _CONTRADICTION_RULES:
            for pattern in rule["patterns"]:
                match = pattern.search(full_text)
                if match:
                    code = rule["code"]
                    msg = rule["message"]
                    violations.append(msg)
                    suggestions.append(f"Revise claim matching '{match.group(0)}' to align with EC theory.")
                    findings.append(
                        GuardrailFinding(
                            guardrail="factual",
                            severity=GuardrailSeverity.ERROR,
                            code=code,
                            message=msg,
                            location=f"matched: '{match.group(0)}'",
                            recommended_action=RecommendedAction.REVISE if not self.strict_mode else RecommendedAction.REGENERATE,
                        )
                    )
                    break

        # 3. Check operational retrieval failure vs. normal sufficiency
        if operational_error:
            findings.append(
                GuardrailFinding(
                    guardrail="factual",
                    severity=GuardrailSeverity.WARNING,
                    code="FACT_RETRIEVAL_ERROR",
                    message=f"Knowledge retrieval was unavailable due to an operational error: {operational_error}",
                    recommended_action=RecommendedAction.WARN,
                )
            )
            suggestions.append("Ensure operational retrieval failure notice is communicated to learner.")

        # 4. Assess grounding support given sufficiency
        if sufficiency == EvidenceSufficiency.NONE:
            # Check for ungrounded empirical supremacy claims
            for pattern in _EMPIRICAL_SUPREMACY_PATTERNS:
                match = pattern.search(full_text)
                if match:
                    severity = GuardrailSeverity.ERROR if self.strict_mode else GuardrailSeverity.WARNING
                    violations.append(f"Ungrounded empirical assertion: '{match.group(0)}'")
                    suggestions.append("Remove specific empirical supremacy numbers when no literature is retrieved.")
                    findings.append(
                        GuardrailFinding(
                            guardrail="factual",
                            severity=severity,
                            code="FACT_UNSUPPORTED_EMPIRICAL",
                            message=f"Specific empirical supremacy claim '{match.group(0)}' made without literature grounding.",
                            location=f"matched: '{match.group(0)}'",
                            recommended_action=RecommendedAction.REVISE if not self.strict_mode else RecommendedAction.REGENERATE,
                        )
                    )

            # Informational notice about ungrounded synthesis
            findings.append(
                GuardrailFinding(
                    guardrail="factual",
                    severity=GuardrailSeverity.INFO,
                    code="FACT_NO_EVIDENCE_SYNTHESIS",
                    message="Response is synthesized from general EC domain principles without direct literature grounding.",
                    recommended_action=RecommendedAction.WARN,
                )
            )

        elif sufficiency == EvidenceSufficiency.PARTIAL:
            findings.append(
                GuardrailFinding(
                    guardrail="factual",
                    severity=GuardrailSeverity.INFO,
                    code="FACT_PARTIAL_EVIDENCE",
                    message="Retrieved literature provides partial evidence; claims should remain cautious.",
                    recommended_action=RecommendedAction.ALLOW,
                )
            )

        elif sufficiency == EvidenceSufficiency.STRONG:
            # Verify that any cited chunk ID matches actual retrieved chunks
            valid_chunk_ids = {c.chunk_id for c in evidence}
            # Search for citations like [chunk-...] or cit-...
            cited_ids = re.findall(r"\b(chunk-[a-zA-Z0-9_\-]+)\b", full_text)
            for cid in cited_ids:
                if cid not in valid_chunk_ids:
                    findings.append(
                        GuardrailFinding(
                            guardrail="factual",
                            severity=GuardrailSeverity.ERROR,
                            code="FACT_INVALID_CITATION_REFERENCE",
                            message=f"Response references chunk ID '{cid}' not present in retrieved evidence.",
                            location=cid,
                            recommended_action=RecommendedAction.REVISE,
                        )
                    )
                    violations.append(f"Invalid citation reference to unknown chunk '{cid}'.")

        # Determine overall pass status: fails only if any finding has severity ERROR
        has_errors = any(f.severity == GuardrailSeverity.ERROR for f in findings)

        return GuardrailCheckResult(
            passed=not has_errors,
            guardrail_name="factual",
            violations=violations,
            remediation_suggestions=suggestions,
            findings=findings,
        )

    def _extract_text(self, candidate_response: Any) -> tuple[str, str]:
        """Extract answer string and combined sections text from candidate."""
        answer = getattr(candidate_response, "answer", "") or ""
        sections_text = ""

        sections = getattr(candidate_response, "sections", None)
        if sections:
            for s in sections:
                title = getattr(s, "title", "")
                content = getattr(s, "content", "")
                sections_text += f"{title}\n{content}\n"

        explanation = getattr(candidate_response, "explanation", None)
        if explanation:
            sections_text += f"{explanation}\n"

        return str(answer), sections_text
