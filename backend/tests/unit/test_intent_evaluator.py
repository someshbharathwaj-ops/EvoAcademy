"""Unit tests for Phase 6 Intent Evaluator."""

import pytest
from app.evaluation.intent_evaluator import evaluate_intent_classification
from app.models.evaluation import TestCase
from app.models.query import IntentType


class MockStaticClassifier:
    """Mock classifier that returns pre-determined predictions."""

    def __init__(self, mapping: dict[str, IntentType], default: IntentType = IntentType.WHAT_IS):
        self.mapping = mapping
        self.default = default

    def classify_with_confidence(self, query: str) -> tuple[IntentType, float]:
        intent = self.mapping.get(query, self.default)
        return intent, 0.95

    def classify(self, query: str) -> IntentType:
        intent, _ = self.classify_with_confidence(query)
        return intent


def test_evaluate_intent_classification_perfect_score() -> None:
    cases = [
        TestCase(case_id="c1", query="q1", expected_intent=IntentType.WHAT_IS),
        TestCase(case_id="c2", query="q2", expected_intent=IntentType.CAN_I_USE),
        TestCase(case_id="c3", query="q3", expected_intent=IntentType.HOW_TO),
        TestCase(case_id="c4", query="q4", expected_intent=IntentType.CODE_HELP),
        TestCase(case_id="c5", query="q5", expected_intent=IntentType.OUT_OF_SCOPE),
    ]
    mapping = {
        "q1": IntentType.WHAT_IS,
        "q2": IntentType.CAN_I_USE,
        "q3": IntentType.HOW_TO,
        "q4": IntentType.CODE_HELP,
        "q5": IntentType.OUT_OF_SCOPE,
    }
    classifier = MockStaticClassifier(mapping)
    report = evaluate_intent_classification(cases, classifier)

    assert report.total_cases == 5
    assert len(report.misclassifications) == 0
    assert report.accuracy == 1.0
    assert report.macro_f1 == 1.0
    assert report.weighted_f1 == 1.0
    assert report.confusion_matrix[IntentType.WHAT_IS.value][IntentType.WHAT_IS.value] == 1


def test_evaluate_intent_classification_partial_errors() -> None:
    cases = [
        TestCase(case_id="c1", query="q1", expected_intent=IntentType.WHAT_IS),
        TestCase(case_id="c2", query="q2", expected_intent=IntentType.WHAT_IS),
        TestCase(case_id="c3", query="q3", expected_intent=IntentType.CODE_HELP),
        TestCase(case_id="c4", query="q4", expected_intent=IntentType.CODE_HELP),
    ]
    # Predict q3 as WHAT_IS instead of CODE_HELP
    mapping = {
        "q1": IntentType.WHAT_IS,
        "q2": IntentType.WHAT_IS,
        "q3": IntentType.WHAT_IS,  # Error
        "q4": IntentType.CODE_HELP,
    }
    classifier = MockStaticClassifier(mapping)
    report = evaluate_intent_classification(cases, classifier)

    assert report.total_cases == 4
    assert len(report.misclassifications) == 1
    assert report.accuracy == 0.75
    assert report.misclassifications[0]["case_id"] == "c3"
    assert report.misclassifications[0]["expected"] == IntentType.CODE_HELP.value
    assert report.misclassifications[0]["predicted"] == IntentType.WHAT_IS.value

    # Check metrics for CODE_HELP
    code_metrics = report.per_intent[IntentType.CODE_HELP.value]
    assert code_metrics.support == 2
    assert code_metrics.recall == 0.5  # 1 out of 2 caught
    assert code_metrics.precision == 1.0  # only 1 predicted, and it was correct


def test_evaluate_intent_empty_cases() -> None:
    classifier = MockStaticClassifier({})
    report = evaluate_intent_classification([], classifier)
    assert report.total_cases == 0
    assert report.accuracy == 0.0
    assert report.macro_f1 == 0.0


def test_confusion_matrix_dimensions() -> None:
    cases = [
        TestCase(case_id="c1", query="q1", expected_intent=IntentType.WHAT_IS),
    ]
    classifier = MockStaticClassifier({"q1": IntentType.WHAT_IS})
    report = evaluate_intent_classification(cases, classifier)

    assert len(report.confusion_matrix) == len(IntentType)
    for intent in IntentType:
        assert intent.value in report.confusion_matrix
        assert len(report.confusion_matrix[intent.value]) == len(IntentType)
