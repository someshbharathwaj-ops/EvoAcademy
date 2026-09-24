"""API route handlers and endpoint placeholders.

Exposes RESTful endpoints for querying the mentor, submitting feedback,
and checking system health. Framework-agnostic placeholders.
"""

from typing import Any

from app.api.schemas import FeedbackRequest, QueryRequest, QueryResponse


class ApiRouter:
    """Dispatches HTTP requests to core mentor surrogate engine.

    Implementation intentionally deferred.
    """

    def __init__(self, mentor_engine: Any = None) -> None:
        self.mentor_engine = mentor_engine

    def health_check(self) -> dict[str, str]:
        """Health check endpoint confirming service status."""
        return {"status": "ok", "service": "evolutionary-mentor-surrogate"}

    def handle_query(self, request: QueryRequest) -> QueryResponse:
        """Handle incoming learner queries.

        TODO: Wire query to EvolutionaryMentor pipeline in future phase.

        Raises:
            NotImplementedError: Endpoint handling is deferred.
        """
        raise NotImplementedError("Query endpoint handler is intentionally deferred.")

    def handle_feedback(self, feedback: FeedbackRequest) -> dict[str, str]:
        """Record learner feedback for evaluation and adaptation.

        TODO: Implement feedback ingestion in future phase.

        Raises:
            NotImplementedError: Feedback handling is deferred.
        """
        raise NotImplementedError("Feedback endpoint handler is intentionally deferred.")
