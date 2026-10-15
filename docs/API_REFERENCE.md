# EvoAcademy — API Reference

**API Version:** v1 (`/api/v1`)  
**Base URL:** `http://127.0.0.1:8000`  
**OpenAPI Specification:** `http://127.0.0.1:8000/openapi.json`  
**Swagger UI:** `http://127.0.0.1:8000/docs`  

---

## 1. Endpoints Overview

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/v1/ask` | Primary mentor query endpoint (processes query, executes retrieval, generates answer). | No |
| `GET` | `/api/v1/health` | Service health telemetry and version check. | No |
| `POST` | `/api/v1/feedback` | Submits learner helpfulness feedback (ratings and comments). | No |
| `GET` | `/` | Root service metadata and navigation index. | No |

---

## 2. Endpoint Details

### 2.1 Query Mentor: `POST /api/v1/ask`

Executes the complete EvoAcademy mentor pipeline: intent classification, hybrid knowledge retrieval, evidence sufficiency scoring, grounded generation, and guardrail validation.

#### Request Headers:
```http
Content-Type: application/json
Accept: application/json
```

#### Request Body (`MentorQueryRequest`):
| Field | Type | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `query` | string | Yes | — | The learner's question (1–2000 characters). |
| `difficulty_level` | string | No | `"beginner"` | Target pedagogical level: `"beginner"`, `"intermediate"`, or `"advanced"`. |
| `conversation_id` | string | No | `null` | Client-generated thread UUID for dialogue continuity. |
| `history` | array | No | `[]` | List of prior dialogue turns for conversational context. |
| `history[].role` | string | Yes | — | Speaker role: `"user"` or `"assistant"`. |
| `history[].content`| string | Yes | — | Prior message text content. |

#### Request Example:
```json
{
  "query": "What is selection pressure in genetic algorithms?",
  "difficulty_level": "intermediate",
  "conversation_id": "conv-1729000000",
  "history": []
}
```

#### Response Body (`MentorResponse`):
```json
{
  "response_id": "resp-1729000001",
  "query_id": "qry-1729000000",
  "intent": "WHAT_IS",
  "confidence": 0.95,
  "answer": "Selection pressure dictates the degree to which higher-fitness candidate solutions are favored during the selection phase of an evolutionary algorithm...",
  "sections": [
    {
      "title": "Formal Definition",
      "content": "The selective bias imposed during reproduction that favors above-average individuals according to the fitness function."
    },
    {
      "title": "Pedagogical Intuition",
      "content": "Consider a biological environment where only fast predators catch prey. High selection pressure quickly eliminates slower individuals..."
    }
  ],
  "guidance": [
    "Experiment with parameter tuning (e.g., tournament size) to observe how exploration/exploitation shifts affect convergence.",
    "Use diversity metrics to monitor population spread and adjust strategies to maintain balance."
  ],
  "code": null,
  "warnings": [],
  "evidence_sufficiency": "strong",
  "follow_up_question": "How might the exploration-exploitation balance differ between single-objective and multi-objective evolutionary algorithms?",
  "citations": [
    {
      "source_id": "eiben_smith_2015",
      "title": "Introduction to Evolutionary Computing",
      "authors": ["A.E. Eiben", "J.E. Smith"],
      "year": 2015,
      "source_type": "textbook",
      "formatted_citation": "Eiben, A. E., & Smith, J. E. (2015). Introduction to Evolutionary Computing. Springer.",
      "confidence": 0.98,
      "chunk_id": "eiben_smith_ch03_0012",
      "section": "Chapter 3: Selection Mechanisms",
      "relevant_text": "Selection pressure represents the driving force in evolutionary algorithms...",
      "page_start_printed": 38,
      "page_end_printed": 41,
      "page_start_pdf": 58,
      "page_end_pdf": 61
    }
  ],
  "is_mock": false
}
```

---

### 2.2 Health Telemetry: `GET /api/v1/health`

Returns the operational status of the EvoAcademy backend service.

#### Response Example:
```json
{
  "status": "ok",
  "service": "Evolutionary Algorithm Mentor Surrogate",
  "version": "0.1.0",
  "environment": "development"
}
```

---

### 2.3 Learner Feedback: `POST /api/v1/feedback`

Submits learner feedback for an individual answer.

#### Request Body (`FeedbackRequest`):
| Field | Type | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `query_id` | string | Yes | — | Query identifier from the `MentorResponse`. |
| `helpful` | boolean | Yes | — | `true` for thumbs-up, `false` for thumbs-down. |
| `rating` | integer | No | `null` | Optional numerical rating from 1 to 5. |
| `comments` | string | No | `null` | Optional learner textual feedback. |
| `conversation_id` | string | No | `null` | Associated conversation thread UUID. |

#### Request Example:
```json
{
  "query_id": "qry-1729000000",
  "helpful": true,
  "rating": 5,
  "comments": "The explanation of exploration vs. exploitation was crystal clear.",
  "conversation_id": "conv-1729000000"
}
```

#### Response Example:
```json
{
  "status": "received",
  "query_id": "qry-1729000000",
  "helpful": true,
  "recorded_at": "2026-10-15T05:00:00.000Z"
}
```

---

## 3. Error Responses & Exception Handling

EvoAcademy returns structured JSON error bodies on failures:

### 3.1 Model Unavailable (`HTTP 503`)
Returned when the local Ollama daemon is offline or the target model (`qwen3:8b`) has not been pulled.
```json
{
  "error": "ModelUnavailableError",
  "message": "Local model service unavailable: Failed to connect to Ollama on http://127.0.0.1:11434.",
  "details": {
    "provider": "ollama",
    "endpoint": "http://127.0.0.1:11434/api/generate",
    "suggestion": "Run 'ollama serve' and 'ollama run qwen3:8b' before querying the mentor."
  }
}
```

### 3.2 Validation Error (`HTTP 422`)
Returned when the incoming request body violates Pydantic schema constraints.
```json
{
  "error": "Validation Error",
  "details": [
    "body -> query: Field required"
  ]
}
```

### 3.3 Domain Error (`HTTP 400`)
Returned on domain-level processing violations.
```json
{
  "error": "IntentClassificationError",
  "message": "Unable to process query text.",
  "details": null
}
```
