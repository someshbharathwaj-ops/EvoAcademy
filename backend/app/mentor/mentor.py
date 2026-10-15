"""Evolutionary Algorithm Mentor Engine interface and orchestrator.

Coordinates the pipeline between query classification, knowledge retrieval,
pedagogical response strategy, and safety guardrails.
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.api.schemas import QueryRequest
from app.mentor.pipeline import MentorPipeline
from app.models.knowledge import Citation
from app.models.learner import LearnerContext
from app.models.query import Query
from app.models.response import MentorResponse


class BaseMentorEngine(ABC):
    """Abstract interface defining the mentor surrogate engine contract."""

    @abstractmethod
    def mentor(
        self,
        query: str | Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Process a learner inquiry and return a pedagogically structured response."""
        raise NotImplementedError


class EvolutionaryMentor(BaseMentorEngine):
    """Orchestrator for the Evolutionary Algorithm Mentor Surrogate system.

    Delegates processing to the centralized MentorPipeline while supporting
    custom dependency injection for future development phases.
    """

    def __init__(
        self,
        router: Optional[object] = None,
        retriever: Optional[object] = None,
        strategy: Optional[object] = None,
        guardrails: Optional[list[object]] = None,
        llm_provider: Optional[object] = None,
        pipeline: Optional[MentorPipeline] = None,
    ) -> None:
        self.router = router
        self.retriever = retriever
        self.strategy = strategy
        self.guardrails = guardrails or []
        self.llm_provider = llm_provider
        self.pipeline = pipeline or MentorPipeline(retriever=retriever)

    def mentor(
        self,
        query: str | Query,
        learner_context: Optional[LearnerContext] = None,
    ) -> MentorResponse:
        """Coordinates pipeline execution from inquiry to verified mentor response."""
        query_text = query.text if isinstance(query, Query) else str(query)
        req = QueryRequest(query=query_text)
        res = self.pipeline.process(req)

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

        # Convert QueryResponse to MentorResponse domain model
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
                "follow_up_question": res.follow_up_question,
                "evidence_sufficiency": res.evidence_sufficiency,
                "is_mock": res.is_mock,
            },
        )
