"""Tests validating benchmark evaluation dataset schema and integrity."""

import json
from pathlib import Path
from app.models.evaluation import TestCase


def test_benchmark_dataset_schema() -> None:
    """Verify that evaluation/datasets/questions.json contains valid TestCase entries."""
    # Resolve path relative to repository root
    repo_root = Path(__file__).resolve().parents[3]
    dataset_path = repo_root / "evaluation" / "datasets" / "questions.json"
    if not dataset_path.exists():
        # Fallback to current working directory check
        dataset_path = Path("evaluation/datasets/questions.json")

    assert dataset_path.exists(), f"evaluation/datasets/questions.json must exist at {dataset_path}."

    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert isinstance(data, list)
    assert len(data) >= 1

    for item in data:
        # Validate that each entry conforms strictly to the TestCase model
        test_case = TestCase(**item)
        assert test_case.case_id.startswith("EC-")
        assert len(test_case.query) > 0
        assert test_case.expected_intent in {"WHAT_IS", "CAN_I_USE", "HOW_TO", "CODE_HELP", "OUT_OF_SCOPE"}
