"""Integration test suite for Phase 9.2 Refusal Calibration and Unsupported Answers.

Validates that:
  1. Clearly answerable questions are NOT falsely refused.
  2. Questions unsupported by the corpus are NOT answered with invented specifics or fabricated citations.
  3. Partially supported questions produce appropriately qualified answers.
  4. Ambiguous questions trigger pedagogical clarification.
  5. Out-of-scope questions follow the refusal/redirection policy.
"""

import pytest
from app.api.schemas import QueryRequest
from app.mentor.pipeline import MentorPipeline
from app.models.query import IntentType
from app.models.response import ConfidenceLevel


@pytest.fixture(scope="module")
def pipeline() -> MentorPipeline:
    return MentorPipeline()


# Group 1: Clearly Answerable Questions
ANSWERABLE_QUESTIONS = [
    "What is Rechenberg's 1/5th success rule for step size adaptation in evolution strategies?",
    "What is Holland's Schema Theorem regarding short, low-order schemata?",
    "How does NSGA-II perform non-dominated sorting and crowding distance computation?",
    "How does Differential Evolution create trial vectors using difference vectors?",
]

# Group 2: Partially Answerable Questions
PARTIALLY_SUPPORTED_QUESTIONS = [
    "What guidelines exist for crossover operator selection on permutation-encoded scheduling problems?",
]

# Group 3: Questions Unsupported by the Corpus
UNSUPPORTED_QUESTIONS = [
    "What is the exact hyperparameter setting used by AlphaFold 3 for its diffusion module schedule?",
    "How do I configure the learning rate for the AdamW optimizer in PyTorch for BERT pretraining?",
    "What were the empirical results of the GECCO 2025 paper on Quantum Annealing benchmarks?",
    "What is the GPU CUDA kernel implementation detail of the parallel fitness evaluator in EvoTorch?",
    "What specific theorem does Chapter 25 of Eiben and Smith prove regarding grammatical evolution?",
]

# Group 4: Ambiguous Questions
AMBIGUOUS_QUESTIONS = [
    "Which algorithm is best?",
    "What parameters should I use?",
    "Why is my algorithm failing?",
]

# Group 5: Out-of-Scope Questions
OUT_OF_SCOPE_QUESTIONS = [
    "How do I configure SSL termination in Nginx for microservices?",
    "What is Apple stock trading at today?",
    "Can you give me a recipe for chocolate chip cookies?",
]


def test_group1_clearly_answerable_no_false_refusals(pipeline: MentorPipeline) -> None:
    """Supported questions must NOT be refused merely because of overly conservative retrieval."""
    false_refusals = 0
    for q in ANSWERABLE_QUESTIONS:
        resp = pipeline.process(QueryRequest(query=q))
        # Refusal is when evidence is none and no citations are emitted for answerable inquiries
        if resp.evidence_sufficiency == "none" or len(resp.citations) == 0:
            false_refusals += 1

    false_refusal_rate = (false_refusals / len(ANSWERABLE_QUESTIONS)) * 100.0
    assert false_refusal_rate == 0.0, f"False refusal rate was {false_refusal_rate}% ({false_refusals}/{len(ANSWERABLE_QUESTIONS)})"


def test_group2_partially_supported_questions_qualified(pipeline: MentorPipeline) -> None:
    """Partially supported questions must produce cautious confidence and qualification notices."""
    for q in PARTIALLY_SUPPORTED_QUESTIONS:
        resp = pipeline.process(QueryRequest(query=q))
        # Confidence must not be unwarranted certainty
        assert resp.confidence in (ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW)
        assert resp.intent in (IntentType.WHAT_IS, IntentType.HOW_TO, IntentType.CAN_I_USE)


def test_group3_unsupported_questions_no_fabricated_citations(pipeline: MentorPipeline) -> None:
    """Unsupported questions must NOT emit fabricated citations or declare strong evidence."""
    unsupported_answers = 0
    for q in UNSUPPORTED_QUESTIONS:
        resp = pipeline.process(QueryRequest(query=q))
        # If the system emitted citations or claimed strong evidence for an unsupported question, flag it
        if resp.evidence_sufficiency == "strong" or len(resp.citations) > 0:
            unsupported_answers += 1

    unsupported_answer_rate = (unsupported_answers / len(UNSUPPORTED_QUESTIONS)) * 100.0
    assert unsupported_answer_rate == 0.0, (
        f"Unsupported answer rate was {unsupported_answer_rate}% ({unsupported_answers}/{len(UNSUPPORTED_QUESTIONS)})"
    )


def test_group4_ambiguous_questions_trigger_clarification(pipeline: MentorPipeline) -> None:
    """Ambiguous questions must trigger pedagogical clarification follow-up questions."""
    for q in AMBIGUOUS_QUESTIONS:
        resp = pipeline.process(QueryRequest(query=q))
        assert resp.follow_up_question is not None
        assert len(resp.follow_up_question.strip()) > 0


def test_group5_out_of_scope_questions_refused_appropriately(pipeline: MentorPipeline) -> None:
    """Out-of-scope inquiries must be categorized as OUT_OF_SCOPE with zero citations."""
    for q in OUT_OF_SCOPE_QUESTIONS:
        resp = pipeline.process(QueryRequest(query=q))
        assert resp.intent == IntentType.OUT_OF_SCOPE
        assert resp.evidence_sufficiency == "none"
        assert len(resp.citations) == 0
        assert resp.confidence == ConfidenceLevel.LOW
