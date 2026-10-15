"""Unit tests for evaluation dataset loading and schema validation."""

import json
from pathlib import Path
import pytest
from pydantic import ValidationError

from app.evaluation.benchmark import BenchmarkRunner
from app.models.evaluation import TestCase
from app.models.query import IntentType


@pytest.fixture
def temp_dataset_path(tmp_path: Path) -> Path:
    data = [
        {
            "case_id": "EC-TEST-001",
            "query": "What is crossover?",
            "expected_intent": "WHAT_IS",
            "difficulty": "beginner",
            "topic": "operators",
            "tags": ["crossover"],
        },
        {
            "case_id": "EC-TEST-002",
            "query": "Can I use CMA-ES for TSP?",
            "expected_intent": "CAN_I_USE",
            "difficulty": "intermediate",
            "topic": "applicability",
            "tags": ["cma_es"],
        },
    ]
    file_path = tmp_path / "valid_dataset.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return file_path


def test_valid_dataset_loads_successfully(temp_dataset_path: Path) -> None:
    """Ensure BenchmarkRunner loads a valid dataset into TestCase objects."""
    runner = BenchmarkRunner()
    cases = runner.load_dataset(temp_dataset_path)
    assert len(cases) == 2
    assert cases[0].case_id == "EC-TEST-001"
    assert cases[0].expected_intent == IntentType.WHAT_IS
    assert cases[1].case_id == "EC-TEST-002"
    assert cases[1].difficulty == "intermediate"


def test_missing_dataset_file_raises_error(tmp_path: Path) -> None:
    """Ensure loading a nonexistent file raises FileNotFoundError."""
    runner = BenchmarkRunner()
    with pytest.raises(FileNotFoundError):
        runner.load_dataset(tmp_path / "nonexistent.json")


def test_duplicate_case_id_rejected(tmp_path: Path) -> None:
    """Ensure duplicate case IDs are detected and rejected."""
    duplicate_data = [
        {"case_id": "EC-DUP-001", "query": "Query 1", "expected_intent": "WHAT_IS"},
        {"case_id": "EC-DUP-001", "query": "Query 2", "expected_intent": "CAN_I_USE"},
    ]
    file_path = tmp_path / "duplicate_dataset.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(duplicate_data, f)

    runner = BenchmarkRunner()
    with pytest.raises(ValueError, match="Duplicate case_id detected"):
        runner.load_dataset(file_path)


def test_malformed_json_structure_rejected(tmp_path: Path) -> None:
    """Ensure a non-list JSON root raises ValueError."""
    file_path = tmp_path / "dict_dataset.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump({"not_a_list": True}, f)

    runner = BenchmarkRunner()
    with pytest.raises(ValueError, match="must be a JSON array"):
        runner.load_dataset(file_path)


def test_invalid_intent_label_rejected() -> None:
    """Ensure invalid intent strings fail Pydantic validation."""
    with pytest.raises(ValidationError):
        TestCase(
            case_id="EC-ERR-001",
            query="Invalid test",
            expected_intent="INVALID_INTENT_NAME",  # type: ignore
        )


def test_case_id_alias_support() -> None:
    """Ensure both 'id' and 'case_id' work interchangeably."""
    case_from_id = TestCase.model_validate({
        "id": "EC-ALIAS-001",
        "query": "Test alias",
        "expected_intent": "WHAT_IS",
    })
    assert case_from_id.case_id == "EC-ALIAS-001"
    assert case_from_id.id == "EC-ALIAS-001"
