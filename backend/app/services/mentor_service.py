"""Application service layer coordinating end-to-end mentoring workflows.

Provides a thin application facade delegating query execution to the single
MentorPipeline without duplicating orchestration logic.
"""

from typing import Optional

from app.api.schemas import QueryRequest, QueryResponse
from app.mentor.pipeline import MentorPipeline
from app.models.knowledge import Citation
from app.models.learner import LearnerContext
from app.models.query import Query
from app.models.response import MentorResponse


class BaseMentorService:
    """Abstract interface for the mentor application service."""

    def process_query(
        self,
        query: Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        raise NotImplementedError


class MentorService(BaseMentorService):
    """Application service wrapping the MentorPipeline."""

    def __init__(self, pipeline: Optional[MentorPipeline] = None) -> None:
        self.pipeline = pipeline or MentorPipeline()

    def process_request(self, request: QueryRequest) -> QueryResponse:
        """Process API QueryRequest directly through the pipeline."""
        return self.pipeline.process(request)

    def process_query(
        self,
        query: Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Processes a domain Query model and returns a MentorResponse."""
        req = QueryRequest(query=query.text, conversation_id=query.conversation_id)
        res = self.process_request(req)
        domain_citations = [
            Citation(
                source_id=c.source_id,
                chunk_id=c.chunk_id,
                formatted_citation=c.formatted_citation,
                confidence=c.confidence,
                title=c.title,
                section=c.section,
                relevant_text=c.relevant_text,
                relevance_score=c.relevance_score,
            )
            for c in res.citations
        ]
        return MentorResponse(
            answer=res.answer,
            intent=res.intent,
            explanation="\n\n".join(f"### {sec.title}\n{sec.content}" for sec in res.sections),
            guidance=res.guidance,
            citations=domain_citations,
            code=res.code,
            confidence=1.0 if res.confidence == "HIGH" else 0.7,
            warnings=res.warnings,
            metadata={
                "response_id": res.response_id,
                "query_id": res.query_id,
                "evidence_sufficiency": res.evidence_sufficiency,
                "is_mock": res.is_mock,
            },
        )
