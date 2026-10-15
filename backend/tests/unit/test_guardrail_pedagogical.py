"""Unit tests for PedagogicalGuardrail."""

import pytest

from app.guardrails.pedagogical import PedagogicalGuardrail
from app.models.query import IntentType
from app.models.response import MentorResponse, ResponseSection


def test_pedagogical_valid_what_is_response() -> None:
    """Ensure standard conceptual WHAT_IS response passes without violations."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Tournament selection chooses the best individual from a randomly drawn subset.",
        intent=IntentType.WHAT_IS,
        sections=[
            ResponseSection(title="Formal Definition", content="A selection operator..."),
            ResponseSection(title="Pedagogical Intuition", content="Creates selection pressure..."),
        ],
        guidance=["Adjust tournament size k to tune pressure."],
    )
    result = guardrail.validate(response, [], intent=IntentType.WHAT_IS)
    assert result.passed is True
    assert len(result.violations) == 0


def test_pedagogical_what_is_unsolicited_code_rejected() -> None:
    """Ensure WHAT_IS response with unsolicited code is flagged as a policy violation."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Tournament selection selects individuals. Here is the code:\n```python\ndef tournament(pop):\n    return pop[0]\n```",
        intent=IntentType.WHAT_IS,
        code="def tournament(pop): return pop[0]",
    )
    result = guardrail.validate(response, [], intent=IntentType.WHAT_IS)
    assert result.passed is False
    assert any(f.code == "PED_UNSOLICITED_CODE" for f in result.findings)


def test_pedagogical_valid_can_i_use_response() -> None:
    """Ensure CAN_I_USE response assessing landscape and asking properties passes."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Applicability depends on problem dimensionality and whether your fitness function is noisy.",
        intent=IntentType.CAN_I_USE,
        sections=[
            ResponseSection(title="Landscape Context", content="Evaluation budget must be considered."),
        ],
        guidance=["Determine if your variables are continuous or discrete."],
        metadata={"follow_up_question": "What is the dimensionality and evaluation cost per individual?"},
    )
    result = guardrail.validate(
        response,
        [],
        intent=IntentType.CAN_I_USE,
        query_text="Can I use CMA-ES?",
    )
    assert result.passed is True


def test_pedagogical_can_i_use_unsupported_verdict_and_missing_inquiry() -> None:
    """Ensure unconditional Yes without inquiring about problem properties triggers warnings."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Yes! CMA-ES will definitely work.",
        intent=IntentType.CAN_I_USE,
        sections=[],
    )
    result = guardrail.validate(response, [], intent=IntentType.CAN_I_USE)
    assert any(f.code == "PED_UNSUPPORTED_VERDICT" for f in result.findings)
    assert any(f.code == "PED_MISSING_PROPERTY_INQUIRY" for f in result.findings)


def test_pedagogical_valid_how_to_response() -> None:
    """Ensure HOW_TO with stepwise formulation passes."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Formulating a genetic algorithm requires 4 sequential steps.",
        intent=IntentType.HOW_TO,
        sections=[
            ResponseSection(title="Step 1: Representation", content="Define binary or real chromosome."),
            ResponseSection(title="Step 2: Fitness Function", content="Formulate evaluation scalar."),
        ],
        guidance=["Follow formulation before code."],
        code="# Skeleton\ndef ga():\n    pass",
    )
    result = guardrail.validate(response, [], intent=IntentType.HOW_TO)
    assert result.passed is True


def test_pedagogical_how_to_excessive_code_dump() -> None:
    """Ensure massive turnkey script dump in HOW_TO triggers guided-learning warning."""
    guardrail = PedagogicalGuardrail(allow_code_dumping=False)
    # Generate 50 lines of code
    massive_code = "\n".join([f"line_{i} = {i}" for i in range(50)])
    response = MentorResponse(
        answer="Here is the complete implementation for your project.",
        intent=IntentType.HOW_TO,
        code=massive_code,
    )
    result = guardrail.validate(response, [], intent=IntentType.HOW_TO)
    assert any(f.code == "PED_EXCESSIVE_CODE_DUMP" for f in result.findings)


def test_pedagogical_valid_code_help_response() -> None:
    """Ensure CODE_HELP providing diagnostic advice without code dumping passes."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="Indexing errors in crossover typically happen when slicing parents of unequal length.",
        intent=IntentType.CODE_HELP,
        sections=[
            ResponseSection(title="Operator Integrity", content="Check chromosome length before cutting."),
        ],
        guidance=["Verify parent lengths with an assertion."],
    )
    result = guardrail.validate(response, [], intent=IntentType.CODE_HELP)
    assert result.passed is True


def test_pedagogical_empty_answer_rejected() -> None:
    """Ensure completely empty candidate answer fails validation."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="   ",
        intent=IntentType.WHAT_IS,
    )
    result = guardrail.validate(response, [], intent=IntentType.WHAT_IS)
    assert result.passed is False
    assert any(f.code == "PED_EMPTY_ANSWER" for f in result.findings)


def test_pedagogical_out_of_scope_redirection() -> None:
    """Ensure clear out-of-scope redirection passes."""
    guardrail = PedagogicalGuardrail()
    response = MentorResponse(
        answer="EvoAcademy is specialized in Evolutionary Computation. I cannot help with recipes, but can explain Genetic Algorithms.",
        intent=IntentType.OUT_OF_SCOPE,
    )
    result = guardrail.validate(response, [], intent=IntentType.OUT_OF_SCOPE)
    assert result.passed is True
