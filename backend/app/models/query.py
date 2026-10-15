"""Query domain models and intent definitions.

Defines the structure of user questions and the central intent enumeration.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class IntentType(str, Enum):
    """Central enumeration of supported mentor intent classifications.

    Initial active intents:
        - WHAT_IS: Conceptual definitions and foundational theory.
        - CAN_I_USE: Algorithmic applicability, constraints, and fitness landscape compatibility.
        - HOW_TO: Pedagogical procedural guidance and algorithmic formulation.

    Future planned intents (reserved for later phases):
        - WHY: Deep theoretical rationale and convergence proof context.
        - COMPARE: Comparative analysis across algorithm paradigms (e.g., GA vs. ES vs. PSO).
        - DEBUG: Diagnosis of premature convergence, genetic drift, or fitness stagnation.
        - RESEARCH: Ingestion and synthesis of recent conference/journal publications.
        - MATHEMATICAL: Formal schemata theorem, Markov chain models, runtime analysis.
        - IMPLEMENTATION: Idiomatic vectorization, parallelization, and data structures.
        - PAPER_EXPLANATION: Socratic walkthrough of seminal evolutionary computing papers.
    """

    WHAT_IS = "WHAT_IS"
    CAN_I_USE = "CAN_I_USE"
    HOW_TO = "HOW_TO"
    CODE_HELP = "CODE_HELP"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class Query(BaseModel):
    """Encapsulates a user inquiry submitted to the mentor surrogate.

    Attributes:
        query_id: Unique identifier for the query instance.
        text: Raw textual question provided by the learner.
        timestamp: Time of query submission.
        conversation_id: Thread/session identifier for contextual dialogue.
        learner_context: Optional context snapshot of learner understanding.
        detected_intent: Optional intent resolved by the IntentClassifier.
        metadata: Arbitrary additional query metadata.
    """

    query_id: str
    text: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    conversation_id: Optional[str] = None
    learner_context: Optional[dict[str, Any]] = None
    detected_intent: Optional[IntentType] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
