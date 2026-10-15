"""Single orchestrating pipeline for the Evolutionary Algorithm Mentor Surrogate.

Coordinates the end-to-end evidence-aware workflow:
    User Query -> Input Validation -> Intent Classification ->
    Knowledge Retrieval -> Evidence Sufficiency Assessment ->
    Mode-Specific Response Generation -> Guardrail Suite Validation ->
    Citation Validation -> Structured API Response
"""

import inspect
import re
from typing import Any, Optional
import uuid

from app.api.schemas import (
    CitationResponse,
    ConfidenceLevel,
    QueryRequest,
    QueryResponse,
)
from app.core.config import settings
from app.core.exceptions import ModelUnavailableError
from app.core.logging import get_logger
from app.guardrails import (
    CodeGuardrail,
    FactualGuardrail,
    GuardrailFinding,
    GuardrailSeverity,
    PedagogicalGuardrail,
    RecommendedAction,
)
from app.knowledge.citation_manager import BaseCitationManager, CitationManager
from app.knowledge.evidence_assessor import (
    EvidenceAssessment,
    EvidenceAssessor,
    EvidenceSufficiency,
)
from app.knowledge.retriever import BaseRetriever, KnowledgeRetriever
from app.knowledge.source_manager import BaseSourceManager, SourceManager
from app.mentor.generator import (
    BaseResponseGenerator,
    DeterministicMockResponseGenerator,
    GeneratedContent,
    get_response_generator,
)
from app.models.query import IntentType
from app.router.intent_classifier import IntentClassifier

logger = get_logger("app.mentor.pipeline")


class MentorPipeline:
    """Central processing pipeline for EvoAcademy mentor requests.

    Orchestrates:
        1. Request validation and query normalization.
        2. Deterministic intent classification with confidence scoring.
        3. Literature retrieval from persistent ChromaDB via KnowledgeRetriever.
        4. Evidence sufficiency assessment (strong, partial, none).
        5. Pedagogical response generation via pluggable BaseResponseGenerator.
        6. Guardrail suite execution (factual, pedagogical, code syntax validation).
        7. Citation provenance validation against retrieved chunks.
        8. Structured output assembly matching the canonical QueryResponse schema.
    """

    def __init__(
        self,
        classifier: Optional[IntentClassifier] = None,
        retriever: Optional[BaseRetriever] = None,
        assessor: Optional[EvidenceAssessor] = None,
        citation_manager: Optional[BaseCitationManager] = None,
        source_manager: Optional[BaseSourceManager] = None,
        generator: Optional[BaseResponseGenerator] = None,
        factual_guardrail: Optional[FactualGuardrail] = None,
        pedagogical_guardrail: Optional[PedagogicalGuardrail] = None,
        code_guardrail: Optional[CodeGuardrail] = None,
    ) -> None:
        self.classifier = classifier or IntentClassifier()
        self._retriever = retriever
        self._assessor = assessor
        self._citation_manager = citation_manager
        self._source_manager = source_manager
        self._generator = generator
        self._factual_guardrail = factual_guardrail
        self._pedagogical_guardrail = pedagogical_guardrail
        self._code_guardrail = code_guardrail

    @property
    def retriever(self) -> BaseRetriever:
        """Lazily initialize KnowledgeRetriever to avoid import-time side effects."""
        if self._retriever is None:
            self._retriever = KnowledgeRetriever(
                top_k=settings.knowledge.top_k_chunks,
                min_score=0.0,
            )
        return self._retriever

    @property
    def assessor(self) -> EvidenceAssessor:
        """Lazily initialize EvidenceAssessor."""
        if self._assessor is None:
            self._assessor = EvidenceAssessor(
                strong_threshold=settings.knowledge.min_relevance_score,
                partial_threshold=0.20,
            )
        return self._assessor

    @property
    def citation_manager(self) -> BaseCitationManager:
        """Lazily initialize CitationManager."""
        if self._citation_manager is None:
            self._citation_manager = CitationManager()
        return self._citation_manager

    @property
    def source_manager(self) -> BaseSourceManager:
        """Lazily initialize SourceManager."""
        if self._source_manager is None:
            self._source_manager = SourceManager()
        return self._source_manager

    @property
    def generator(self) -> BaseResponseGenerator:
        """Lazily initialize pluggable response generator."""
        if self._generator is None:
            prov = (settings.llm.provider or "mock").lower()
            if prov in ("mock", "deterministic"):
                self._generator = DeterministicMockResponseGenerator()
            elif prov in ("ollama", "qwen3"):
                self._generator = get_response_generator(
                    provider="ollama",
                    base_url=settings.llm.base_url,
                    model=settings.llm.model,
                    temperature=settings.llm.temperature,
                    max_tokens=settings.llm.max_tokens,
                    timeout_seconds=settings.llm.timeout_seconds,
                    retry_attempts=settings.llm.retry_attempts,
                    retry_backoff_factor=settings.llm.retry_backoff_factor,
                )
            else:
                self._generator = get_response_generator(provider=prov)
        return self._generator

    @property
    def factual_guardrail(self) -> FactualGuardrail:
        """Lazily initialize FactualGuardrail."""
        if self._factual_guardrail is None:
            self._factual_guardrail = FactualGuardrail(
                strict_mode=settings.guardrails.strict_mode
            )
        return self._factual_guardrail

    @property
    def pedagogical_guardrail(self) -> PedagogicalGuardrail:
        """Lazily initialize PedagogicalGuardrail."""
        if self._pedagogical_guardrail is None:
            self._pedagogical_guardrail = PedagogicalGuardrail(
                allow_code_dumping=settings.mentor.code_dumping_allowed
            )
        return self._pedagogical_guardrail

    @property
    def code_guardrail(self) -> CodeGuardrail:
        """Lazily initialize CodeGuardrail."""
        if self._code_guardrail is None:
            self._code_guardrail = CodeGuardrail()
        return self._code_guardrail

    @retriever.setter
    def retriever(self, value: BaseRetriever) -> None:
        self._retriever = value

    @generator.setter
    def generator(self, value: BaseResponseGenerator) -> None:
        self._generator = value

    @staticmethod
    def _prepare_conversation_history(history: Optional[list[Any]], current_query: str) -> list[Any]:
        """Bound and sanitize conversation history for multi-turn reasoning."""
        if not history:
            return []
        # Retain at most the last 6 messages (3 turns)
        bounded = list(history[-6:])
        sanitized = []
        q_norm = current_query.strip().lower()
        for idx, item in enumerate(bounded):
            role = getattr(item, "role", "")
            content = getattr(item, "content", "")
            if not content or not str(content).strip():
                continue
            # Prevent duplicate if client already appended the current query as the last message in history
            if idx == len(bounded) - 1 and role == "user" and str(content).strip().lower() == q_norm:
                continue
            sanitized.append(item)
        return sanitized

    @staticmethod
    def _resolve_retrieval_query(query: str, history: list[Any]) -> str:
        """Resolve anaphoric or contextual follow-up references using prior dialogue context.

        Preserves original query if it is already self-contained or if no prior history exists.
        """
        clean_q = query.strip()
        if not history:
            return clean_q

        q_lower = clean_q.lower()

        # Check if query is anaphoric or context-dependent
        anaphoric_patterns = [
            r"^(why|how|what|when|where)\s+(is|are|does|do|can|would|should)\s+(it|this|that|they)",
            r"^(can you|could you|please)?\s*explain\s+(the\s+)?(second|first|third|next|previous|other|that|this)\s+(step|part|equation|formula|point|algorithm|concept)",
            r"^give\s+me\s+a\s+(simpler|better|different|concrete|practical)\s+(example|explanation|analogy)",
            r"^how\s+does\s+this\s+differ",
            r"^what\s+if\s+the\s+",
            r"^why\s+is\s+mutation\s+needed",
            r"^why\s+is\s+crossover\s+needed",
            r"^why\s+is\s+selection\s+needed",
            r"^why\s+is\s+it\s+needed",
            r"^why\s+does\s+that\s+happen",
            r"^what\s+does\s+the\s+(second|first)\s+objective\s+mean",
        ]
        is_context_dependent = any(re.search(pat, q_lower) for pat in anaphoric_patterns)

        # EA entities to match against query and prior turns
        ea_entities = [
            "genetic algorithm", "genetic algorithms", "evolution strategy", "evolution strategies",
            "differential evolution", "nsga-ii", "nsga", "cma-es", "particle swarm",
            "ant colony", "multi-objective", "pareto", "fitness proportionate",
            "tournament selection", "simulated annealing"
        ]
        has_explicit_ea_entity = any(entity in q_lower for entity in ea_entities)

        if not is_context_dependent and has_explicit_ea_entity:
            return clean_q

        # Extract dominant EA topic from prior turns (most recent turn first)
        discovered_topic: Optional[str] = None
        for item in reversed(history):
            content = str(getattr(item, "content", "")).lower()
            for entity in ea_entities:
                if entity in content:
                    discovered_topic = entity
                    break
            if discovered_topic:
                break

        if not discovered_topic:
            return clean_q

        # Resolve query with the discovered topic context
        if "simpler example" in q_lower or "simpler" in q_lower:
            return f"simpler example of {discovered_topic}"
        if "mutation" in q_lower and "mutation" not in discovered_topic:
            return f"{clean_q} in {discovered_topic}"
        if "crossover" in q_lower and "crossover" not in discovered_topic:
            return f"{clean_q} in {discovered_topic}"
        if "selection" in q_lower and "selection" not in discovered_topic:
            return f"{clean_q} in {discovered_topic}"
        if "second objective" in q_lower or "objective" in q_lower:
            return f"{clean_q} in {discovered_topic}"

        return f"{clean_q} in {discovered_topic}"

    def ask(self, request: QueryRequest) -> QueryResponse:
        """Alias for process() for backward compatibility with query workflows."""
        return self.process(request)

    def process(self, request: QueryRequest) -> QueryResponse:
        """Process a learner inquiry and return a structured, grounded mentor response.

        Args:
            request: Validated QueryRequest from the API layer.

        Returns:
            Evidence-aware, structured QueryResponse conforming strictly to schema.
        """
        query_text = request.query.strip()
        history = self._prepare_conversation_history(request.history, query_text)
        retrieval_query = self._resolve_retrieval_query(query_text, history)

        intent, raw_conf = self.classifier.classify_with_confidence(query_text)

        # Map numerical confidence to categorical ConfidenceLevel
        if intent == IntentType.OUT_OF_SCOPE:
            confidence_level = ConfidenceLevel.LOW
        elif raw_conf >= 0.85:
            confidence_level = ConfidenceLevel.HIGH
        elif raw_conf >= 0.65:
            confidence_level = ConfidenceLevel.MEDIUM
        else:
            confidence_level = ConfidenceLevel.LOW

        query_id = f"qry-{uuid.uuid4().hex[:10]}"
        response_id = f"resp-{uuid.uuid4().hex[:12]}"

        # Step 1: Knowledge Retrieval
        retrieved_chunks = []
        operational_error: Optional[str] = None

        if intent != IntentType.OUT_OF_SCOPE:
            try:
                retrieved_chunks = self.retriever.retrieve(
                    query=retrieval_query,
                    top_k=settings.knowledge.top_k_chunks,
                )
            except Exception as exc:
                operational_error = str(exc)
                logger.error("Retrieval operational error: %s", exc, exc_info=True)

        # Step 2: Evidence Sufficiency Assessment
        assessment: EvidenceAssessment = self.assessor.assess(
            query=retrieval_query,
            intent=intent,
            chunks=retrieved_chunks,
            operational_error=operational_error,
        )

        # Reflect evidence sufficiency in final confidence level
        if assessment.sufficiency == EvidenceSufficiency.PARTIAL:
            if confidence_level == ConfidenceLevel.HIGH:
                confidence_level = ConfidenceLevel.MEDIUM
        elif assessment.sufficiency == EvidenceSufficiency.NONE and intent != IntentType.OUT_OF_SCOPE:
            confidence_level = ConfidenceLevel.LOW

        # Step 3: Response Generation
        try:
            gen_kwargs = {
                "query_text": query_text,
                "intent": intent,
                "evidence": assessment.chunks,
                "sufficiency": assessment.sufficiency,
                "confidence": confidence_level,
                "difficulty_level": request.difficulty_level,
            }
            try:
                sig = inspect.signature(self.generator.generate)
                if "history" in sig.parameters or any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
                    gen_kwargs["history"] = history
            except Exception:
                gen_kwargs["history"] = history

            try:
                generated = self.generator.generate(**gen_kwargs)
            except TypeError as te:
                if "history" in str(te):
                    gen_kwargs.pop("history", None)
                    generated = self.generator.generate(**gen_kwargs)
                else:
                    raise

            if not isinstance(generated, GeneratedContent):
                generated = GeneratedContent(
                    answer=str(getattr(generated, "answer", generated or "Response generation format error.")),
                    warnings=["[WARNING] Generator produced non-standard response structure."],
                    is_mock=True,
                )
        except ModelUnavailableError:
            # Re-raise explicit provider unavailability so caller/route knows real generation failed
            raise
        except Exception as exc:
            logger.error("Response generator invocation failure: %s", exc, exc_info=True)
            if not getattr(self.generator, "is_mock", True):
                raise ModelUnavailableError(
                    f"Real generator failure ({type(self.generator).__name__}): {exc}"
                ) from exc
            generated = GeneratedContent(
                answer=(
                    "I am currently unable to generate a response because the generation service "
                    "encountered an operational error. Please check generator availability and retry."
                ),
                warnings=[f"[ERROR] Response generator unavailable: {str(exc)}"],
                is_mock=True,
            )

        # Step 4: Guardrail Suite Validation
        guardrail_findings: list[GuardrailFinding] = []

        if settings.guardrails.factual_check_enabled:
            try:
                factual_res = self.factual_guardrail.validate(
                    candidate_response=generated,
                    evidence=assessment.chunks,
                    query_text=query_text,
                    intent=intent,
                    sufficiency=assessment.sufficiency,
                    operational_error=operational_error,
                )
                guardrail_findings.extend(factual_res.findings)
            except Exception as exc:
                logger.error("Factual guardrail execution failure: %s", exc, exc_info=True)
                guardrail_findings.append(
                    GuardrailFinding(
                        guardrail="factual",
                        severity=GuardrailSeverity.WARNING,
                        code="GUARDRAIL_EXECUTION_FAILURE",
                        message=f"Factual guardrail failed during execution: {str(exc)}",
                        recommended_action=RecommendedAction.WARN,
                    )
                )

        if settings.guardrails.pedagogical_check_enabled:
            try:
                ped_res = self.pedagogical_guardrail.validate(
                    candidate_response=generated,
                    evidence=assessment.chunks,
                    intent=intent,
                    difficulty_level=request.difficulty_level,
                    query_text=query_text,
                )
                guardrail_findings.extend(ped_res.findings)
            except Exception as exc:
                logger.error("Pedagogical guardrail execution failure: %s", exc, exc_info=True)
                guardrail_findings.append(
                    GuardrailFinding(
                        guardrail="pedagogical",
                        severity=GuardrailSeverity.WARNING,
                        code="GUARDRAIL_EXECUTION_FAILURE",
                        message=f"Pedagogical guardrail failed during execution: {str(exc)}",
                        recommended_action=RecommendedAction.WARN,
                    )
                )

        if settings.guardrails.code_verification_enabled:
            try:
                code_res = self.code_guardrail.validate(
                    candidate_response=generated,
                    evidence=assessment.chunks,
                )
                guardrail_findings.extend(code_res.findings)
            except Exception as exc:
                logger.error("Code guardrail execution failure: %s", exc, exc_info=True)
                guardrail_findings.append(
                    GuardrailFinding(
                        guardrail="code",
                        severity=GuardrailSeverity.WARNING,
                        code="GUARDRAIL_EXECUTION_FAILURE",
                        message=f"Code guardrail failed during execution: {str(exc)}",
                        recommended_action=RecommendedAction.WARN,
                    )
                )

        # Step 5: Citation Validation and Provenance
        citations: list[CitationResponse] = []
        if (
            assessment.sufficiency in {EvidenceSufficiency.STRONG, EvidenceSufficiency.PARTIAL}
            and intent != IntentType.OUT_OF_SCOPE
            and assessment.chunks
        ):
            target_chunks = assessment.chunks
            if getattr(generated, "cited_chunk_ids", None):
                target_chunk_set = set(generated.cited_chunk_ids)
                filtered = [c for c in assessment.chunks if c.chunk_id in target_chunk_set]
                if filtered:
                    target_chunks = filtered

            raw_citations = self.citation_manager.build_citation_responses(
                chunks=target_chunks,
                source_manager=self.source_manager,
            )
            # Validate that every citation maps to a genuine retrieved chunk ID and registered source
            citations = self.citation_manager.validate_citations(
                citations=raw_citations,
                valid_chunks=assessment.chunks,
                source_manager=self.source_manager,
            )

        # Step 6: Consolidate Warnings and Findings
        warnings = list(generated.warnings)
        if operational_error:
            warnings.append(
                f"[WARNING] Knowledge retrieval was unavailable due to an operational error: {operational_error}"
            )

        for finding in guardrail_findings:
            if finding.severity in {GuardrailSeverity.WARNING, GuardrailSeverity.ERROR}:
                warnings.append(
                    f"[{finding.severity.upper()} - {finding.guardrail.upper()}] {finding.message}"
                )

        # Step 7: Assemble final schema response
        return QueryResponse(
            response_id=response_id,
            query_id=query_id,
            intent=intent,
            answer=generated.answer,
            sections=generated.sections,
            guidance=generated.guidance,
            citations=citations,
            confidence=confidence_level,
            code=generated.code,
            warnings=warnings,
            follow_up_question=generated.follow_up_question,
            evidence_sufficiency=assessment.sufficiency.value,
            guardrail_findings=guardrail_findings,
            is_mock=generated.is_mock,
        )
