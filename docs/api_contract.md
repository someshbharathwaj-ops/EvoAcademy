# Frontend-Backend API Contract

This document formalizes the HTTP communication contract between the Next.js frontend and the FastAPI backend.

---

## 1. Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health status and readiness check. |
| `POST` | `/ask` | Primary mentoring endpoint. Submits user query and receives structured response. |

---

## 2. Health Endpoint: `GET /health`

### Response `200 OK`
```json
{
  "status": "ok",
  "service": "evolutionary-mentor-surrogate",
  "version": "0.1.0"
}
```

---

## 3. Ask Endpoint: `POST /ask`

### Request Body (`QueryRequest`)
```json
{
  "query": "What is tournament selection in genetic algorithms?",
  "conversation_id": "conv-550e8400-e29b-41d4-a716-446655440000",
  "learner_id": "user-1234",
  "difficulty_level": "beginner"
}
```

### Response Body (`MentorResponsePayload`) `200 OK`
```json
{
  "response_id": "resp-7b89d412-f28a-40a1-9a71-6573c52a4e21",
  "intent": "WHAT_IS",
  "answer": "Tournament selection is a selection operator where individuals from a population are chosen by holding a tournament among a randomly chosen subset of individuals...",
  "sections": [
    {
      "title": "Definition",
      "content": "A selection mechanism that runs several 'tournaments' among a few individuals chosen at random from the population."
    },
    {
      "title": "Intuition",
      "content": "Imagine sampling k players randomly and picking the fittest. A larger tournament size k increases selection pressure."
    },
    {
      "title": "Example",
      "content": "With tournament size k=2 (binary tournament), two individuals are sampled: candidate A (fitness=10) and candidate B (fitness=15). Candidate B wins."
    },
    {
      "title": "Why it matters",
      "content": "It allows easy tuning of selection pressure, does not require global fitness scaling, and works naturally in parallel environments."
    }
  ],
  "citations": [
    {
      "source_id": "eiben_smith_2015_intro_ec",
      "title": "Introduction to Evolutionary Computing",
      "authors": ["A.E. Eiben", "J.E. Smith"],
      "year": 2015,
      "source_type": "TEXTBOOK",
      "url": "https://doi.org/10.1007/978-3-662-44874-8",
      "formatted_citation": "Eiben & Smith (2015), Chapter 3: Selection Mechanisms",
      "confidence": 0.98
    }
  ],
  "confidence": "HIGH",
  "warnings": [],
  "code": null,
  "follow_up_question": "Would you like to examine how tournament size k influences the risk of premature convergence?"
}
```

---

## 4. Confidence Enum

Allowed values:
- `HIGH`: Fully supported by multiple Tier 1/2 peer-reviewed sources.
- `MEDIUM`: Grounded in general literature with minor inference.
- `LOW`: Sparse literature grounding; flagged with caveats.

---

## 5. Intent Enum

- `WHAT_IS`: Conceptual foundations and definitions.
- `CAN_I_USE`: Fitness landscape applicability and operator suitability.
- `HOW_TO`: Procedural formulation and pedagogical design.
