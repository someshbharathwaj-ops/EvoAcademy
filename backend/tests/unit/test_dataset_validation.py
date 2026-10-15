"""Unit tests for Phase 9 answer quality evaluation dataset validation."""

import json
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DATASET_PATH = REPO_ROOT / "evaluation" / "datasets" / "answer_quality_v1.json"
GOLD_PATH = REPO_ROOT / "evaluation" / "datasets" / "claim_evidence_gold.json"


def test_answer_quality_dataset_schema():
    assert DATASET_PATH.exists(), f"Dataset file not found at {DATASET_PATH}"
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        cases = json.load(f)

    assert isinstance(cases, list)
    assert len(cases) >= 60, f"Expected at least 60 cases, got {len(cases)}"

    case_ids = set()
    valid_categories = {
        "foundational_concepts",
        "algorithmic_procedures",
        "theory_and_math",
        "research_papers",
        "suitability_can_i_use",
        "how_to_procedure",
        "code_help_debugging",
        "insufficient_evidence",
        "out_of_scope",
        "ambiguous_clarification",
    }
    valid_intents = {"WHAT_IS", "CAN_I_USE", "HOW_TO", "CODE_HELP", "OUT_OF_SCOPE", "CLARIFY"}

    for case in cases:
        # Check required fields
        assert "case_id" in case and case["case_id"], "Missing case_id"
        assert case["case_id"] not in case_ids, f"Duplicate case_id: {case['case_id']}"
        case_ids.add(case["case_id"])

        assert "category" in case and case["category"] in valid_categories, f"Invalid category: {case.get('category')}"
        assert "user_question" in case and case["user_question"].strip(), "Missing user_question"
        assert "expected_intent" in case and case["expected_intent"] in valid_intents, f"Invalid intent: {case.get('expected_intent')}"
        assert "required_concepts" in case and isinstance(case["required_concepts"], list)
        assert "forbidden_behaviors" in case and isinstance(case["forbidden_behaviors"], list)
        assert "expected_evidence_behavior" in case
        assert "expected_citation_behavior" in case
        assert "difficulty" in case


def test_claim_evidence_gold_schema():
    assert GOLD_PATH.exists(), f"Gold dataset file not found at {GOLD_PATH}"
    with open(GOLD_PATH, "r", encoding="utf-8") as f:
        claims = json.load(f)

    assert isinstance(claims, list)
    assert len(claims) >= 5, f"Expected at least 5 reviewed claims, got {len(claims)}"

    for claim in claims:
        assert "claim_id" in claim and claim["claim_id"]
        assert "claim_text" in claim and claim["claim_text"]
        assert "is_factual" in claim
        assert "supporting_source_id" in claim
        assert "support_level" in claim
        assert claim["support_level"] in {"fully_supports", "partially_supports", "unsupported", "not_supported", "out_of_scope"}
