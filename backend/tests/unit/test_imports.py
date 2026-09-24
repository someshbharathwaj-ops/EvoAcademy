"""Test that all packages and modules in the application can be cleanly imported."""

import importlib
import pytest


@pytest.mark.parametrize(
    "module_name",
    [
        "app",
        "app.main",
        "app.core",
        "app.core.config",
        "app.core.logging",
        "app.core.exceptions",
        "app.models",
        "app.models.query",
        "app.models.response",
        "app.models.knowledge",
        "app.models.learner",
        "app.models.evaluation",
        "app.router",
        "app.router.intent_classifier",
        "app.mentor",
        "app.mentor.mentor",
        "app.mentor.policies",
        "app.mentor.response_strategy",
        "app.knowledge",
        "app.knowledge.retriever",
        "app.knowledge.knowledge_store",
        "app.knowledge.source_manager",
        "app.knowledge.citation_manager",
        "app.llm",
        "app.llm.base",
        "app.llm.provider",
        "app.guardrails",
        "app.guardrails.factual",
        "app.guardrails.pedagogical",
        "app.guardrails.code",
        "app.evaluation",
        "app.evaluation.evaluator",
        "app.evaluation.metrics",
        "app.evaluation.benchmark",
        "app.services",
        "app.services.mentor_service",
        "app.api",
        "app.api.routes",
        "app.api.schemas",
    ],
)
def test_module_import(module_name: str) -> None:
    """Ensure that every module can be imported without syntax or runtime error."""
    mod = importlib.import_module(module_name)
    assert mod is not None
