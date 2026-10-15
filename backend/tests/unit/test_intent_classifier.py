"""Unit tests for the Phase 1 deterministic IntentClassifier."""

import pytest
from app.models.query import IntentType, Query
from app.router.intent_classifier import IntentClassifier


@pytest.fixture
def classifier() -> IntentClassifier:
    return IntentClassifier(confidence_threshold=0.70)


def test_classify_what_is_queries(classifier: IntentClassifier) -> None:
    queries = [
        "What is tournament selection in genetic algorithms?",
        "Define crossover operator",
        "What are Pareto fronts in multi-objective optimization?",
        "Explain fitness landscape",
        "What does premature convergence mean?",
    ]
    for q in queries:
        assert classifier.classify(q) == IntentType.WHAT_IS, f"Failed for query: {q}"


def test_classify_can_i_use_queries(classifier: IntentClassifier) -> None:
    queries = [
        "Can I use CMA-ES for high-dimensional discrete combinatorial optimization?",
        "Is Differential Evolution suitable for highly constrained problems?",
        "Should I use Genetic Algorithms if fitness evaluations take 10 minutes?",
        "Can we use NSGA-II for 20 objective optimization problems?",
        "Can GA handle non-linear equality constraints?",
    ]
    for q in queries:
        assert classifier.classify(q) == IntentType.CAN_I_USE, f"Failed for query: {q}"


def test_classify_how_to_queries(classifier: IntentClassifier) -> None:
    queries = [
        "How do I implement a genetic algorithm to solve the Traveling Salesperson Problem?",
        "How to formulate a fitness function for structural weight minimization?",
        "How can I design a crossover operator for permutations?",
        "Steps to implement elitism in Python",
        "Guide me to formulate the knapsack problem for GA",
    ]
    for q in queries:
        assert classifier.classify(q) == IntentType.HOW_TO, f"Failed for query: {q}"


def test_classify_code_help_queries(classifier: IntentClassifier) -> None:
    queries = [
        "Debug this crossover operator: IndexError: list index out of range",
        "Why does my Python code produce a syntax error in mutation?",
        "Fix my code: def mutate(individual): individual[0] = 1",
        "Traceback error in selection loop",
        "Code snippet bug in population evaluation",
    ]
    for q in queries:
        assert classifier.classify(q) == IntentType.CODE_HELP, f"Failed for query: {q}"


def test_classify_out_of_scope_queries(classifier: IntentClassifier) -> None:
    queries = [
        "What is the weather in Tokyo today?",
        "Give me a chocolate cake recipe",
        "Who directed the movie Inception?",
        "Tell me about politics and elections",
    ]
    for q in queries:
        assert classifier.classify(q) == IntentType.OUT_OF_SCOPE, f"Failed for query: {q}"


def test_query_object_support(classifier: IntentClassifier) -> None:
    q = Query(query_id="q-1", text="What is mutation rate?")
    assert classifier.classify(q) == IntentType.WHAT_IS


def test_confidence_scoring(classifier: IntentClassifier) -> None:
    intent, conf = classifier.classify_with_confidence("What is genetic drift?")
    assert intent == IntentType.WHAT_IS
    assert conf >= 0.70
