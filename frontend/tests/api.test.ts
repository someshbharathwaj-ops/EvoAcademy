import { describe, it, expect, vi, beforeEach } from "vitest";
import { askMentor, checkBackendHealth, submitFeedback, ApiError } from "@/lib/api";
import { QueryRequest, QueryResponse } from "@/types/mentor";

describe("Frontend API Client Layer", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("checks backend health successfully when server returns 200", async () => {
    const mockHealth = {
      status: "ok",
      service: "EvoAcademy - Evolutionary Algorithm Mentor Surrogate",
      version: "0.1.0",
      environment: "development",
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => mockHealth,
    } as Response);

    const health = await checkBackendHealth();
    expect(health.status).toBe("ok");
    expect(health.service).toContain("EvoAcademy");
  });

  it("categorizes connection failures as backend_unavailable", async () => {
    global.fetch = vi.fn().mockRejectedValue(new Error("Failed to fetch"));

    await expect(checkBackendHealth()).rejects.toThrowError(ApiError);
    try {
      await checkBackendHealth();
    } catch (err: any) {
      expect(err.errorType).toBe("backend_unavailable");
    }
  });

  it("sends questions with exact QueryRequest schema and parses QueryResponse", async () => {
    const mockResponse: QueryResponse = {
      response_id: "resp-test-123",
      query_id: "qry-test-456",
      intent: "WHAT_IS",
      answer: "A Genetic Algorithm is a metaheuristic optimization technique...",
      sections: [],
      guidance: ["Define fitness function", "Configure selection operator"],
      citations: [
        {
          source_id: "eiben_smith_2015_ch03",
          title: "Introduction to Evolutionary Computing",
          authors: ["A.E. Eiben", "J.E. Smith"],
          year: 2015,
          source_type: "textbook",
          formatted_citation: "Eiben & Smith (2015)",
          confidence: 1.0,
          chunk_id: "eiben_smith_2015_ch03_0001",
          section: "Chapter 3: What Is an Evolutionary Algorithm?",
          page_start: 25,
          page_end: 27,
        },
      ],
      confidence: "HIGH",
      warnings: [],
      follow_up_question: "How does selection pressure affect convergence?",
      evidence_sufficiency: "strong",
      guardrail_findings: [],
      is_mock: false,
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => mockResponse,
    } as Response);

    const req: QueryRequest = {
      query: "What is a Genetic Algorithm?",
      difficulty_level: "beginner",
    };

    const res = await askMentor(req);

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/ask"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify(req),
      })
    );
    expect(res.response_id).toBe("resp-test-123");
    expect(res.evidence_sufficiency).toBe("strong");
    expect(res.citations.length).toBe(1);
    expect(res.is_mock).toBe(false);
  });

  it("categorizes HTTP 503 as model_unavailable without masking error detail", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 503,
      json: async () => ({
        detail: "The configured model service is currently unavailable: Connection refused",
      }),
    } as Response);

    try {
      await askMentor({ query: "Test question" });
      expect.unreachable();
    } catch (err: any) {
      expect(err).toBeInstanceOf(ApiError);
      expect(err.errorType).toBe("model_unavailable");
      expect(err.status).toBe(503);
      expect(err.message).toContain("Connection refused");
    }
  });

  it("handles client-side request timeout cleanly", async () => {
    const controller = new AbortController();
    controller.abort();

    global.fetch = vi.fn().mockImplementation((_url, options) => {
      if (options?.signal?.aborted) {
        const error = new DOMException("The user aborted a request.", "AbortError");
        return Promise.reject(error);
      }
      return new Promise(() => {});
    });

    try {
      await askMentor({ query: "Test timeout" }, controller.signal);
      expect.unreachable();
    } catch (err: any) {
      expect(err).toBeInstanceOf(ApiError);
      expect(err.errorType).toBe("timeout");
    }
  });

  it("submits learner feedback to /api/v1/feedback", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ status: "recorded", query_id: "qry-test-456" }),
    } as Response);

    const res = await submitFeedback({
      query_id: "qry-test-456",
      helpful: true,
      rating: 5,
      comments: "Excellent explanation",
    });

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/feedback"),
      expect.objectContaining({
        method: "POST",
      })
    );
    expect(res.status).toBe("recorded");
  });
});
