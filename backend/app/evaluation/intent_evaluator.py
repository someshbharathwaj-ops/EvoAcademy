"""Dedicated intent classification evaluation engine for EvoAcademy.

Computes exact classification accuracy, per-intent precision, recall, F1,
macro-averaged F1, weighted-averaged F1, full 5x5 confusion matrix, and
itemized misclassifications with confidence scores.
"""

from typing import Any, Optional
from app.models.evaluation import IntentClassMetrics, IntentClassificationReport, TestCase
from app.models.query import IntentType
from app.router.intent_classifier import BaseIntentClassifier, IntentClassifier

ALL_INTENTS = [
    IntentType.WHAT_IS.value,
    IntentType.CAN_I_USE.value,
    IntentType.HOW_TO.value,
    IntentType.CODE_HELP.value,
    IntentType.OUT_OF_SCOPE.value,
]


def evaluate_intent_classification(
    cases: list[TestCase],
    classifier: Optional[BaseIntentClassifier] = None,
) -> IntentClassificationReport:
    """Evaluates intent classification across a collection of test cases.

    Args:
        cases: Benchmark test cases with expected_intent ground truth.
        classifier: Classifier instance to evaluate (defaults to IntentClassifier()).

    Returns:
        Structured IntentClassificationReport containing precision/recall/F1,
        confusion matrix, and diagnostic misclassifications.
    """
    clf = classifier or IntentClassifier()
    total = len(cases)
    if total == 0:
        return IntentClassificationReport(
            total_cases=0,
            accuracy=0.0,
            macro_f1=0.0,
            weighted_f1=0.0,
            per_intent={},
            confusion_matrix={i: {j: 0 for j in ALL_INTENTS} for i in ALL_INTENTS},
            misclassifications=[],
        )

    # Initialize confusion matrix: [expected][predicted] = count
    confusion: dict[str, dict[str, int]] = {
        exp: {pred: 0 for pred in ALL_INTENTS}
        for exp in ALL_INTENTS
    }

    correct_count = 0
    misclassifications: list[dict[str, Any]] = []

    for tc in cases:
        exp_str = tc.expected_intent.value if hasattr(tc.expected_intent, "value") else str(tc.expected_intent)
        pred_intent, conf = clf.classify_with_confidence(tc.query)
        pred_str = pred_intent.value if hasattr(pred_intent, "value") else str(pred_intent)

        # Update confusion matrix
        if exp_str in confusion and pred_str in confusion[exp_str]:
            confusion[exp_str][pred_str] += 1
        else:
            # Handle unknown labels if any
            if exp_str not in confusion:
                confusion[exp_str] = {p: 0 for p in ALL_INTENTS}
            confusion[exp_str][pred_str] = confusion[exp_str].get(pred_str, 0) + 1

        if exp_str == pred_str:
            correct_count += 1
        else:
            misclassifications.append({
                "case_id": tc.case_id,
                "query": tc.query,
                "expected": exp_str,
                "predicted": pred_str,
                "confidence": round(conf, 4),
            })

    accuracy = round(correct_count / total, 4)

    # Compute per-intent Precision, Recall, F1
    per_intent: dict[str, IntentClassMetrics] = {}
    f1_list: list[float] = []
    weighted_f1_sum = 0.0

    for intent in ALL_INTENTS:
        # True Positives: expected == intent and predicted == intent
        tp = confusion.get(intent, {}).get(intent, 0)
        # False Positives: expected != intent and predicted == intent
        fp = sum(confusion.get(other, {}).get(intent, 0) for other in ALL_INTENTS if other != intent)
        # False Negatives: expected == intent and predicted != intent
        fn = sum(confusion.get(intent, {}).get(other, 0) for other in ALL_INTENTS if other != intent)
        support = tp + fn

        precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
        recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
        f1 = round((2 * precision * recall) / (precision + recall), 4) if (precision + recall) > 0 else 0.0

        per_intent[intent] = IntentClassMetrics(
            support=support,
            true_positives=tp,
            false_positives=fp,
            false_negatives=fn,
            precision=precision,
            recall=recall,
            f1_score=f1,
        )

        f1_list.append(f1)
        weighted_f1_sum += f1 * support

    macro_f1 = round(sum(f1_list) / len(f1_list), 4) if f1_list else 0.0
    weighted_f1 = round(weighted_f1_sum / total, 4) if total > 0 else 0.0

    return IntentClassificationReport(
        total_cases=total,
        accuracy=accuracy,
        macro_f1=macro_f1,
        weighted_f1=weighted_f1,
        per_intent=per_intent,
        confusion_matrix=confusion,
        misclassifications=misclassifications,
    )
