"""Test that interfaces and implementations conform to architectural contracts."""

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
from app.router.intent_classifier import BaseIntentClassifier, IntentClassifier
from app.services.mentor_service import BaseMentorService, MentorService


def test_intent_classifier_implementation_and_contract() -> None:
    """Verify IntentClassifier processes queries and BaseIntentClassifier enforces contract."""
    # Base abstract class raises NotImplementedError
    class DummyClassifier(BaseIntentClassifier):
        def classify(self, query: str | Query) -> IntentType:
            return super().classify(query)

        def classify_with_confidence(self, query: str | Query) -> tuple[IntentType, float]:
            return super().classify_with_confidence(query)

    dummy = DummyClassifier()
    with pytest.raises(NotImplementedError):
        dummy.classify("test")

    # Concrete IntentClassifier resolves intent
    classifier = IntentClassifier()
    assert classifier.classify("What is Differential Evolution?") == IntentType.WHAT_IS


def test_retriever_contract() -> None:
    """Ensure BaseRetriever enforces abstract contract."""
    from app.knowledge.retriever import BaseRetriever

    class DummyRetriever(BaseRetriever):
        def retrieve(self, query, top_k=5, filters=None):
            return super().retrieve(query, top_k, filters)

    dummy = DummyRetriever()
    with pytest.raises(NotImplementedError):
        dummy.retrieve("genetic drift")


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


def test_guardrails_implementation_and_contract() -> None:
    """Ensure BaseGuardrail enforces abstract contract while concrete guardrails execute."""
    from app.guardrails.factual import BaseGuardrail, GuardrailCheckResult

    class DummyGuardrail(BaseGuardrail):
        def validate(self, candidate_response, evidence, **kwargs):
            return super().validate(candidate_response, evidence, **kwargs)

    dummy = DummyGuardrail()
    candidate = MentorResponse(
        answer="A genetic algorithm is a metaheuristic inspired by natural selection.",
        intent=IntentType.WHAT_IS,
    )
    with pytest.raises(NotImplementedError):
        dummy.validate(candidate, [])

    factual_res = FactualGuardrail().validate(candidate, [])
    assert isinstance(factual_res, GuardrailCheckResult)

    ped_res = PedagogicalGuardrail().validate(candidate, [])
    assert isinstance(ped_res, GuardrailCheckResult)

    code_res = CodeGuardrail().validate(candidate, [])
    assert isinstance(code_res, GuardrailCheckResult)


def test_llm_provider_factory_and_stubs() -> None:
    """Ensure LLMProviderFactory instantiates stubs and deferred providers raise appropriately."""
    stub = LLMProviderFactory.create_llm_provider("placeholder")
    assert isinstance(stub, PlaceholderLLMProvider)
    with pytest.raises(NotImplementedError):
        stub.generate([])


def test_mentor_service_implementation_and_contract() -> None:
    """Ensure BaseMentorService raises NotImplementedError while MentorService executes."""
    base_service = BaseMentorService()
    q = Query(query_id="s1", text="What is mutation?")
    with pytest.raises(NotImplementedError):
        base_service.process_query(q)

    # Concrete service processes query
    service = MentorService()
    res = service.process_query(q)
    assert res is not None
    assert res.intent == IntentType.WHAT_IS
    assert len(res.answer) > 0
