"""Unit tests for CodeGuardrail."""

import pytest

from app.guardrails.code import CodeGuardrail
from app.guardrails.factual import GuardrailSeverity
from app.models.query import IntentType
from app.models.response import MentorResponse, ResponseSection


def test_code_guardrail_valid_python() -> None:
    """Ensure syntactically valid Python code passes without errors."""
    guardrail = CodeGuardrail()
    code_text = (
        "def tournament_selection(population, k=3):\n"
        "    import random\n"
        "    selected = random.sample(population, k)\n"
        "    return max(selected, key=lambda ind: ind['fitness'])\n"
    )
    response = MentorResponse(
        answer="Here is the tournament selection logic.",
        intent=IntentType.HOW_TO,
        code=code_text,
    )
    result = guardrail.validate(response, [])
    assert result.passed is True
    assert len(result.violations) == 0


def test_code_guardrail_invalid_python_syntax_with_location() -> None:
    """Ensure invalid Python syntax is detected with exact line and column."""
    guardrail = CodeGuardrail()
    # Missing colon and invalid syntax on line 2
    invalid_code = (
        "def mutate(individual, rate)\n"
        "    return individual\n"
    )
    response = MentorResponse(
        answer="Here is the snippet:\n```python\n" + invalid_code + "\n```",
        intent=IntentType.HOW_TO,
        code=None,
    )
    result = guardrail.validate(response, [])
    assert result.passed is False
    assert any(f.code == "CODE_SYNTAX_ERROR" for f in result.findings)
    finding = next(f for f in result.findings if f.code == "CODE_SYNTAX_ERROR")
    assert finding.severity == GuardrailSeverity.ERROR
    assert "line 1" in finding.location.lower()


def test_code_guardrail_multiple_code_blocks() -> None:
    """Ensure multiple code blocks across answer and sections are validated."""
    from app.mentor.generator import GeneratedContent

    guardrail = CodeGuardrail()
    valid_block = "```python\nx = [1, 2, 3]\n```"
    invalid_block = "```python\ndef broken(:\n    pass\n```"
    response = GeneratedContent(
        answer=f"Block 1:\n{valid_block}",
        sections=[
            ResponseSection(title="Block 2", content=invalid_block),
        ],
    )
    result = guardrail.validate(response, [])
    assert result.passed is False
    assert any(f.code == "CODE_SYNTAX_ERROR" for f in result.findings)


def test_code_guardrail_empty_code_blocks_pass() -> None:
    """Ensure empty code blocks pass cleanly without false alarms."""
    guardrail = CodeGuardrail()
    response = MentorResponse(
        answer="```python\n\n```",
        intent=IntentType.HOW_TO,
        code="   ",
    )
    result = guardrail.validate(response, [])
    assert result.passed is True
    assert len(result.violations) == 0


def test_code_guardrail_response_without_code_passes() -> None:
    """Ensure response containing no code passes without warnings."""
    guardrail = CodeGuardrail()
    response = MentorResponse(
        answer="Genetic drift refers to random fluctuations in allele frequencies.",
        intent=IntentType.WHAT_IS,
        code=None,
    )
    result = guardrail.validate(response, [])
    assert result.passed is True
    assert len(result.findings) == 0


def test_code_guardrail_non_python_language_reported_as_unvalidated() -> None:
    """Ensure non-Python snippets are flagged as unvalidated without failing."""
    guardrail = CodeGuardrail()
    js_snippet = "```javascript\nconsole.log('Running GA in JS');\n```"
    response = MentorResponse(
        answer=f"In JavaScript:\n{js_snippet}",
        intent=IntentType.HOW_TO,
    )
    result = guardrail.validate(response, [])
    assert result.passed is True
    assert any(f.code == "CODE_UNVALIDATED_LANG" for f in result.findings)


def test_code_guardrail_unclosed_markdown_fence() -> None:
    """Ensure unclosed fenced block is handled safely."""
    guardrail = CodeGuardrail()
    unclosed = "Some explanation:\n```python\ndef test():\n    return 42"
    response = MentorResponse(
        answer=unclosed,
        intent=IntentType.HOW_TO,
    )
    result = guardrail.validate(response, [])
    assert result.passed is True  # Valid python inside unclosed fence parsed


def test_code_guardrail_valid_syntax_does_not_imply_correctness() -> None:
    """Demonstrate that AST syntax validation passes for algorithmically wrong code.

    This test establishes the core architectural limitation:
    Syntactically valid Python does not guarantee algorithmic correctness or convergence.
    """
    guardrail = CodeGuardrail()
    # Algorithmically completely wrong: genetic algorithm returns constant 42
    wrong_algorithm = (
        "def genetic_algorithm(objective_fn, generations=100):\n"
        "    # Intentionally incorrect: returns constant without running optimization\n"
        "    return 42\n"
    )
    response = MentorResponse(
        answer="Here is the GA optimizer.",
        intent=IntentType.HOW_TO,
        code=wrong_algorithm,
    )
    result = guardrail.validate(response, [])
    # Syntax validation passes because syntax is legal Python, despite incorrect algorithm
    assert result.passed is True
    assert len(result.violations) == 0
