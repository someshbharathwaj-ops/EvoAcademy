"""Learner domain models representing user context and pedagogical state.

Captures knowledge progression, background, and historical interactions
to allow adaptive mentoring in future iterations.
"""

from typing import Any
from pydantic import BaseModel, Field


class LearnerContext(BaseModel):
    """Represents the pedagogical background and tracking state of a learner.

    Attributes:
        learner_id: Unique learner profile identifier.
        known_concepts: List of concepts the learner is already familiar with.
        current_topic: Focus area within Evolutionary Computation (e.g., 'selection_pressure').
        previous_questions: Chronological list of past queries or interaction summaries.
        difficulty_level: Self-reported or inferred proficiency ('beginner', 'intermediate', 'advanced').
        preferences: Optional dictionary of pedagogical preferences (e.g., math-heavy vs. code-first).
    """

    learner_id: str
    known_concepts: list[str] = Field(default_factory=list)
    current_topic: str | None = None
    previous_questions: list[str] = Field(default_factory=list)
    difficulty_level: str = "beginner"
    preferences: dict[str, Any] = Field(default_factory=dict)
