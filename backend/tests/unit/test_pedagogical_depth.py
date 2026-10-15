"""Unit tests for pedagogical depth, conceptual clarity, and explanation richness."""

import pytest
from app.knowledge.evidence_assessor import EvidenceSufficiency
from app.mentor.generator import (
    DeterministicMockResponseGenerator,
    OllamaResponseGenerator,
)
from app.models.knowledge import KnowledgeChunk
from app.models.query import IntentType
from app.models.response import ConfidenceLevel


@pytest.fixture
def sample_ea_chunk() -> KnowledgeChunk:
    return KnowledgeChunk(
        chunk_id="eiben_smith_ch03_01",
        source_id="eiben_smith_2015",
        source_title="Introduction to Evolutionary Computing",
        content=(
            "An evolutionary algorithm maintains a population of candidate solutions. "
            "Variation operators (mutation and crossover) explore the search space, "
            "while selection pressure directs the search toward higher fitness."
        ),
        section="Chapter 3: Evolutionary Architecture",
    )


def test_what_is_pedagogical_depth(sample_ea_chunk: KnowledgeChunk) -> None:
    generator = DeterministicMockResponseGenerator()
    resp = generator.generate(
        query_text="What is an evolutionary algorithm?",
        intent=IntentType.WHAT_IS,
        evidence=[sample_ea_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        confidence=ConfidenceLevel.HIGH,
    )

    answer = resp.answer
    # Must be multi-paragraph
    paragraphs = [p.strip() for p in answer.split("\n\n") if p.strip()]
    assert len(paragraphs) >= 3, "Expected at least 3 well-developed paragraphs for conceptual WHAT_IS query"

    # Core concepts must be connected
    lower_ans = answer.lower()
    assert "population" in lower_ans
    assert "selection pressure" in lower_ans
    assert "exploration" in lower_ans
    assert "exploitation" in lower_ans
    assert "mutation" in lower_ans
    assert "crossover" in lower_ans

    # Must contain an illustrative example
    assert "example" in lower_ans or "binary chromosome" in lower_ans

    # Must provide guided action steps and follow up question
    assert len(resp.guidance) >= 2
    assert resp.follow_up_question is not None
    assert resp.follow_up_question.endswith("?")


def test_can_i_use_pedagogical_depth(sample_ea_chunk: KnowledgeChunk) -> None:
    generator = DeterministicMockResponseGenerator()
    resp = generator.generate(
        query_text="Can I use an Evolution Strategy for continuous optimization?",
        intent=IntentType.CAN_I_USE,
        evidence=[sample_ea_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        confidence=ConfidenceLevel.HIGH,
    )

    answer = resp.answer
    paragraphs = [p.strip() for p in answer.split("\n\n") if p.strip()]
    assert len(paragraphs) >= 2

    lower_ans = answer.lower()
    assert "no free lunch" in lower_ans or "inductive bias" in lower_ans
    assert "landscape" in lower_ans or "continuous" in lower_ans


def test_how_to_procedural_depth(sample_ea_chunk: KnowledgeChunk) -> None:
    generator = DeterministicMockResponseGenerator()
    resp = generator.generate(
        query_text="How do I implement rank-based selection?",
        intent=IntentType.HOW_TO,
        evidence=[sample_ea_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        confidence=ConfidenceLevel.HIGH,
    )

    answer = resp.answer
    paragraphs = [p.strip() for p in answer.split("\n\n") if p.strip()]
    assert len(paragraphs) >= 2

    lower_ans = answer.lower()
    assert "representation" in lower_ans or "genotype" in lower_ans
    assert "fitness" in lower_ans or "selection" in lower_ans


def test_code_help_diagnostic_depth(sample_ea_chunk: KnowledgeChunk) -> None:
    generator = DeterministicMockResponseGenerator()
    resp = generator.generate(
        query_text="Help debug premature convergence in my genetic algorithm.",
        intent=IntentType.CODE_HELP,
        evidence=[sample_ea_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        confidence=ConfidenceLevel.HIGH,
    )

    answer = resp.answer
    paragraphs = [p.strip() for p in answer.split("\n\n") if p.strip()]
    assert len(paragraphs) >= 2

    lower_ans = answer.lower()
    assert "premature convergence" in lower_ans or "diversity" in lower_ans
    assert "stochastic" in lower_ans or "selection pressure" in lower_ans


def test_ollama_prompt_builder_includes_pedagogical_depth_rules(sample_ea_chunk: KnowledgeChunk) -> None:
    generator = OllamaResponseGenerator()
    prompt = generator.build_prompt(
        query_text="Explain crossover operators in Genetic Algorithms",
        intent=IntentType.WHAT_IS,
        evidence=[sample_ea_chunk],
        sufficiency=EvidenceSufficiency.STRONG,
        difficulty_level="intermediate",
    )

    assert "PEDAGOGICAL EXPLANATION DEPTH" in prompt
    assert "2 to 4 meaningful paragraphs" in prompt or "2-4 meaningful paragraphs" in prompt
    assert "population diversity" in prompt
    assert "selection pressure" in prompt
    assert "exploration" in prompt and "exploitation" in prompt
    assert "illustrative example" in prompt
