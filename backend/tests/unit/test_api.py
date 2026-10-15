"""Unit and API integration tests for EvoAcademy FastAPI endpoints."""

from fastapi.testclient import TestClient
import pytest

from app.api.schemas import ConfidenceLevel, QueryResponse
from app.main import app
from app.models.query import IntentType


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_endpoints(client: TestClient) -> None:
    """Test both /health and /api/v1/health endpoints."""
    for path in ["/health", "/api/v1/health"]:
        response = client.get(path)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data
        assert "service" in data


def test_root_endpoint(client: TestClient) -> None:
    """Test root information endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "/docs" in data["docs_url"]


def test_ask_what_is_mode(client: TestClient) -> None:
    """Test WHAT_IS pedagogical mode inquiry."""
    payload = {
        "query": "What is tournament selection in genetic algorithms?",
        "difficulty_level": "beginner",
    }
    response = client.post("/api/v1/ask", json=payload)
    assert response.status_code == 200

    data = response.json()
    parsed = QueryResponse(**data)
    assert parsed.intent == IntentType.WHAT_IS
    assert parsed.is_mock is True
    assert len(parsed.sections) == 4
    assert any(s.title == "Formal Definition" for s in parsed.sections)
    assert len(parsed.warnings) > 0
    assert parsed.confidence == ConfidenceLevel.HIGH


def test_ask_can_i_use_mode(client: TestClient) -> None:
    """Test CAN_I_USE pedagogical mode inquiry."""
    payload = {
        "query": "Can I use CMA-ES for high-dimensional discrete combinatorial optimization?",
    }
    response = client.post("/api/v1/ask", json=payload)
    assert response.status_code == 200

    data = response.json()
    parsed = QueryResponse(**data)
    assert parsed.intent == IntentType.CAN_I_USE
    assert parsed.is_mock is True
    assert any(s.title == "Verdict & Landscape Context" for s in parsed.sections)
    assert any(s.title == "Recommended Alternatives" for s in parsed.sections)


def test_ask_how_to_mode(client: TestClient) -> None:
    """Test HOW_TO pedagogical mode inquiry."""
    payload = {
        "query": "How do I implement a genetic algorithm to solve the Traveling Salesperson Problem?",
    }
    response = client.post("/api/v1/ask", json=payload)
    assert response.status_code == 200

    data = response.json()
    parsed = QueryResponse(**data)
    assert parsed.intent == IntentType.HOW_TO
    assert parsed.is_mock is True
    assert parsed.code is not None
    assert "evolutionary_cycle" in parsed.code
    assert any(s.title == "Step 1: Problem & Objective Formulation" for s in parsed.sections)


def test_ask_code_help_mode(client: TestClient) -> None:
    """Test CODE_HELP pedagogical mode inquiry."""
    payload = {
        "query": "Debug this crossover operator: IndexError: list index out of range in tournament loop",
    }
    response = client.post("/api/v1/ask", json=payload)
    assert response.status_code == 200

    data = response.json()
    parsed = QueryResponse(**data)
    assert parsed.intent == IntentType.CODE_HELP
    assert parsed.is_mock is True
    assert any(s.title == "Operator Integrity & Mutation Semantics" for s in parsed.sections)


def test_ask_out_of_scope_query(client: TestClient) -> None:
    """Test out-of-scope query handling."""
    payload = {
        "query": "What is the chocolate cake recipe?",
    }
    response = client.post("/api/v1/ask", json=payload)
    assert response.status_code == 200

    data = response.json()
    parsed = QueryResponse(**data)
    assert parsed.intent == IntentType.OUT_OF_SCOPE
    assert parsed.confidence == ConfidenceLevel.LOW
    assert any("outside the scope" in w.lower() for w in parsed.warnings)


def test_ask_empty_query_rejected(client: TestClient) -> None:
    """Ensure empty query returns HTTP 422 Unprocessable Entity."""
    response = client.post("/api/v1/ask", json={"query": ""})
    assert response.status_code == 422
    data = response.json()
    assert "error" in data


def test_ask_whitespace_query_rejected(client: TestClient) -> None:
    """Ensure purely whitespace query returns HTTP 422 Unprocessable Entity."""
    response = client.post("/api/v1/ask", json={"query": "   \n\t   "})
    assert response.status_code == 422
    data = response.json()
    assert "error" in data


def test_ask_missing_query_field_rejected(client: TestClient) -> None:
    """Ensure payload missing query field returns HTTP 422."""
    response = client.post("/api/v1/ask", json={"conversation_id": "abc"})
    assert response.status_code == 422


def test_ask_alias_endpoint(client: TestClient) -> None:
    """Verify legacy /ask alias works identically to /api/v1/ask."""
    response = client.post("/ask", json={"query": "Define genetic algorithm"})
    assert response.status_code == 200
    assert response.json()["intent"] == "WHAT_IS"


def test_feedback_endpoint(client: TestClient) -> None:
    """Verify /api/v1/feedback records user ratings."""
    payload = {
        "query_id": "qry-12345",
        "helpful": True,
        "rating": 5,
        "comments": "Great pedagogical explanation!",
    }
    response = client.post("/api/v1/feedback", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "recorded"
    assert data["query_id"] == "qry-12345"
