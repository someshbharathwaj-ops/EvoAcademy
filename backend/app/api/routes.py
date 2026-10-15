"""API route definitions and endpoints for EvoAcademy.

Exposes RESTful endpoints for health checks, learner inquiry processing,
and feedback recording, delegating to the single MentorPipeline.
"""

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.schemas import (
    FeedbackRequest,
    HealthResponse,
    QueryRequest,
    QueryResponse,
)
from app.core.config import get_config
from app.core.exceptions import ModelUnavailableError
from app.core.logging import get_logger
from app.mentor.pipeline import MentorPipeline

logger = get_logger("app.api.routes")
router = APIRouter()
ApiRouter = router  # Backward-compatible alias for existing imports

# Global pipeline singleton instance for route dependency injection
_pipeline_instance: Optional[MentorPipeline] = None


def get_pipeline() -> MentorPipeline:
    """Dependency provider for MentorPipeline."""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = MentorPipeline()
    return _pipeline_instance


@router.get("/health", response_model=HealthResponse, tags=["Health"])
@router.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Service health and readiness check."""
    config = get_config()
    return HealthResponse(
        status="ok",
        service=config.app.name,
        version=config.app.version,
        environment=config.app.environment,
    )


@router.post("/api/v1/ask", response_model=QueryResponse, status_code=status.HTTP_200_OK, tags=["Mentor"])
@router.post("/ask", response_model=QueryResponse, status_code=status.HTTP_200_OK, tags=["Mentor"], include_in_schema=False)
def ask_mentor(
    request: QueryRequest,
    pipeline: MentorPipeline = Depends(get_pipeline),
) -> QueryResponse:
    """Handle incoming learner queries and return structured pedagogical guidance.

    Validates the inquiry, routes it through deterministic intent classification,
    and returns a structured response matching the pedagogical API contract.
    """
    # Sanitize logging: log inquiry length and metadata, avoid logging sensitive user details
    logger.info(
        "Processing learner inquiry: length=%d chars, difficulty=%s, has_conversation=%s",
        len(request.query),
        request.difficulty_level,
        bool(request.conversation_id),
    )

    try:
        response = pipeline.process(request)
        logger.info(
            "Resolved inquiry response_id=%s with intent=%s confidence=%s",
            response.response_id,
            response.intent.value,
            response.confidence.value,
        )
        return response
    except ModelUnavailableError as e:
        logger.error("Configured model unavailable: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"The configured model service is currently unavailable: {str(e)}",
        )
    except Exception as e:
        logger.error("Error processing inquiry in MentorPipeline: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while formulating the mentor response.",
        )


@router.post("/api/v1/feedback", status_code=status.HTTP_200_OK, tags=["Feedback"])
def submit_feedback(feedback: FeedbackRequest) -> dict[str, str]:
    """Record learner feedback for evaluation and continuous adaptation."""
    logger.info(
        "Received feedback for query_id=%s, rating=%d, conversation_id=%s",
        feedback.query_id,
        feedback.rating,
        feedback.conversation_id,
    )
    return {
        "status": "recorded",
        "query_id": feedback.query_id,
        "conversation_id": feedback.conversation_id or "",
    }
