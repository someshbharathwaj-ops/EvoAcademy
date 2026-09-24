"""Test that interfaces and placeholder implementations raise NotImplementedError as intended."""

import pytest
from app.evaluation.evaluator import MentorEvaluator
from app.guardrails.code import CodeGuardrail
from app.guardrails.factual import FactualGuardrail
from app.guardrails.pedagogical import PedagogicalGuardrail
from app.knowledge.retriever import KnowledgeRetriever
from app.llm.provider import LLMProviderFactory, PlaceholderLLMProvider
from app.mentor.mentor import EvolutionaryMentor
from app.mentor.policies import CanIUsePolicy, HowToPolicy, WhatIsPolicy
from app.models.query import IntentType, Query
from app.models.response import MentorResponse
from app.router.intent_classifier import IntentClassifier


def test_intent_classifier_placeholder() -> None:
    """Ensure IntentClassifier.classify raises NotImplementedError."""
    classifier = IntentClassifier()
    with pytest.raises(NotImplementedError):
        classifier.classify("What is Differential Evolution?")


def test_retriever_placeholder() -> None:
    """Ensure KnowledgeRetriever.retrieve raises NotImplementedError."""
    retriever = KnowledgeRetriever()
    with pytest.raises(NotImplementedError):
        retriever.retrieve("genetic drift")


def test_mentor_policies_guidelines() -> None:
    """Ensure mentor policies provide structured guidelines but defer prompt generation."""
    what_is = WhatIsPolicy()
    assert what_is.target_intent == IntentType.WHAT_IS
    assert len(what_is.get_structural_guidelines()) == 4

    can_i_use = CanIUsePolicy()
    assert can_i_use.target_intent == IntentType.CAN_I_USE
    assert len(can_i_use.get_structural_guidelines()) == 6

    how_to = HowToPolicy()
    assert how_to.target_intent == IntentType.HOW_TO
    assert len(how_to.get_structural_guidelines()) == 7

    # Ensure build_prompt_guidance raises NotImplementedError
    q = Query(query_id="q1", text="test")
    with pytest.raises(NotImplementedError):
        what_is.build_prompt_guidance(q, [])


def test_guardrails_placeholders() -> None:
    """Ensure guardrails raise NotImplementedError on validate."""
    candidate = MentorResponse(
        answer="test",
        intent=IntentType.WHAT_IS,
    )

    with pytest.raises(NotImplementedError):
        FactualGuardrail().validate(candidate, [])

    with pytest.raises(NotImplementedError):
        PedagogicalGuardrail().validate(candidate, [])

    with pytest.raises(NotImplementedError):
        CodeGuardrail().validate(candidate, [])


def test_llm_provider_factory_and_stubs() -> None:
    """Ensure LLMProviderFactory instantiates stubs and deferred providers raise appropriately."""
    stub = LLMProviderFactory.create_llm_provider("placeholder")
    assert isinstance(stub, PlaceholderLLMProvider)
    with pytest.raises(NotImplementedError):
        stub.generate([])


def test_mentor_service_placeholder() -> None:
    """Ensure MentorService.process_query raises NotImplementedError."""
    from app.services.mentor_service import MentorService
    service = MentorService()
    q = Query(query_id="s1", text="test query")
    with pytest.raises(NotImplementedError):
        service.process_query(q)

