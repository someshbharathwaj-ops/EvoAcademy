"""Unit tests for Phase 6 Intent Classifier upgrade."""

import pytest
from app.models.query import IntentType
from app.router.intent_classifier import IntentClassifier


@pytest.fixture
def classifier() -> IntentClassifier:
    return IntentClassifier(confidence_threshold=0.70)


def test_classify_with_confidence_returns_tuple(classifier: IntentClassifier) -> None:
    intent, conf = classifier.classify_with_confidence("What is tournament selection?")
    assert intent == IntentType.WHAT_IS
    assert 0.0 <= conf <= 1.0
    assert conf >= 0.70


def test_code_help_symptoms_and_tracebacks(classifier: IntentClassifier) -> None:
    code_queries = [
        "Why does my fitness loop freeze after 10 generations in Python?",
        "My GA code is stuck in an infinite loop: while True: evolve()",
        "My fitness values are all NaN or Inf during evaluation",
        "All my individuals converged prematurely to identical clones, how to fix?",
        "Population size drops to 0: IndexError: list index out of range",
        "TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'",
        "AttributeError: 'Individual' object has no attribute 'fitness'",
        "def mutate(genome): for i in range(len(genome)): genome[i] = random.random()",
        "Why is my selection operator running so slow in Python?",
    ]
    for q in code_queries:
        intent, conf = classifier.classify_with_confidence(q)
        assert intent == IntentType.CODE_HELP, f"Expected CODE_HELP for '{q}', got {intent}"
        assert conf > 0.5


def test_out_of_scope_rejection(classifier: IntentClassifier) -> None:
    out_of_scope_queries = [
        "How do I set up a REST API using Express in Node.js?",
        "What is the capital city of France?",
        "Explain Shor's quantum factoring algorithm and quantum phase estimation",
        "How do I configure an Nginx reverse proxy with Let's Encrypt SSL?",
        "Give me a recipe for chocolate chip cookies",
        "Write a SQL query to join users and orders table",
        "How do I train a CNN in PyTorch for computer vision classification?",
        "What is the weather like in Tokyo today?",
    ]
    for q in out_of_scope_queries:
        intent, conf = classifier.classify_with_confidence(q)
        assert intent == IntentType.OUT_OF_SCOPE, f"Expected OUT_OF_SCOPE for '{q}', got {intent}"


def test_legitimate_ec_questions_not_rejected_as_out_of_scope(classifier: IntentClassifier) -> None:
    ec_queries = [
        "What is fitness proportional selection?",
        "Can I use NSGA-II for multi-objective optimization?",
        "How to choose mutation rate in differential evolution?",
        "Explain chromosome encoding for graph coloring",
        "What is self-adaptation of strategy parameters in Evolution Strategies?",
    ]
    for q in ec_queries:
        intent = classifier.classify(q)
        assert intent != IntentType.OUT_OF_SCOPE, f"Legitimate EC query rejected as OUT_OF_SCOPE: '{q}'"


def test_priority_conflict_resolution(classifier: IntentClassifier) -> None:
    # Query with 'how to' but debugging / traceback code symptom should resolve to CODE_HELP
    q = "How do I fix this IndexError in my tournament selection code?"
    assert classifier.classify(q) == IntentType.CODE_HELP

    # Query with non-EC out of scope takes precedence over generic question words
    q = "What is the capital of Australia?"
    assert classifier.classify(q) == IntentType.OUT_OF_SCOPE


def test_short_and_ambiguous_queries(classifier: IntentClassifier) -> None:
    # Short query fallback or best match
    assert classifier.classify("selection") == IntentType.WHAT_IS
    assert classifier.classify("crossover") == IntentType.WHAT_IS
    # Empty query fallback
    assert classifier.classify("") == IntentType.OUT_OF_SCOPE


def test_determinism(classifier: IntentClassifier) -> None:
    query = "Can Differential Evolution handle constraints effectively?"
    results = [classifier.classify_with_confidence(query) for _ in range(20)]
    first_res = results[0]
    for r in results:
        assert r == first_res, "Intent classification must be strictly deterministic"
