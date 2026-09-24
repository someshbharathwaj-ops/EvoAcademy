"""API request and response schemas for the mentor surrogate service.

Decouples external HTTP payloads from internal domain models.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field

from app.models.query import IntentType


class QueryRequest(BaseModel):
    """Incoming user inquiry schema.

    Attributes:
        query: Learner's natural language question.
        conversation_id: Optional session identifier for conversational continuity.
        learner_id: Optional learner profile identifier.
        difficulty_level: Optional target depth ('beginner', 'intermediate', 'advanced').
    """

    query: str = Field(..., description="The evolutionary computation question to ask.")
    conversation_id: Optional[str] = Field(None, description="Active dialogue thread id.")
    learner_id: Optional[str] = Field(None, description="Learner profile id.")
    difficulty_level: Optional[str] = Field("beginner", description="Target pedagogical depth.")


class CitationResponse(BaseModel):
    """Schema for individual citations attached to the response."""

    source_id: str
    formatted_citation: str
    confidence: float


class QueryResponse(BaseModel):
    """Outgoing mentor answer payload.

    Attributes:
        query_id: Unique identifier for tracking and feedback.
        intent: Detected question intent.
        answer: Primary synthesized answer.
        guidance: Actionable pedagogical advice steps.
        citations: Grounded literature references.
        code: Optional pseudocode or code block.
        warnings: Potential pitfalls or caveats.
    """

    query_id: str
    intent: IntentType
    answer: str
    guidance: list[str] = Field(default_factory=list)
    citations: list[CitationResponse] = Field(default_factory=list)
    code: Optional[str] = None
    warnings: list[str] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    """Learner feedback schema for active evaluation and continuous improvement."""

    query_id: str
    helpful: bool
    rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = None
