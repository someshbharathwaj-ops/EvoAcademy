"""Response domain models encapsulating mentor output.

Defines the structure of answers, pedagogical guidance, code snippets,
and attribution citations produced by the system.
"""

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.models.knowledge import Citation
from app.models.query import IntentType


class ConfidenceLevel(str, Enum):
    """Categorical confidence score for mentor response assertions."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ResponseSection(BaseModel):
    """Pedagogically structured section of a mentor response."""

    title: str = Field(..., description="Section title (e.g., 'Definition', 'Intuition', 'Example').")
    content: str = Field(..., description="Educational content for this section.")


class MentorResponse(BaseModel):
    """Structured response synthesized by the evolutionary mentor.

    Attributes:
        answer: Primary synthesized pedagogical or conceptual response.
        intent: The intent category under which this response was formulated.
        explanation: Deeper theoretical or intuitive rationale.
        guidance: Actionable, step-by-step mentoring guidance for the learner.
        citations: List of source citations grounding the response claims.
        code: Optional illustrative or pseudocode implementation (if appropriate).
        confidence: System confidence score for the generated answer [0.0 - 1.0].
        warnings: Pedagogical or algorithmic cautions (e.g., convergence caveats).
        metadata: Execution and trace metadata (latency, tokens, guardrail checks).
    """

    answer: str
    intent: IntentType
    explanation: Optional[str] = None
    guidance: Optional[list[str]] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    code: Optional[str] = None
    confidence: float = 1.0
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
