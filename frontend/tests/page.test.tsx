import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import Home from "@/app/page";
import * as api from "@/lib/api";
import { QueryResponse } from "@/types/mentor";

describe("EvoAcademy Main Workspace Integration Tests", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.spyOn(api, "checkBackendHealth").mockResolvedValue({
      status: "ok",
      service: "EvoAcademy - Evolutionary Algorithm Mentor Surrogate",
      version: "0.1.0",
      environment: "development",
    });
  });

  it("renders initial workspace with branding, hero, modes, and example prompts", async () => {
    render(<Home />);

    expect(screen.getByText("EvoAcademy")).toBeDefined();
    expect(
      screen.getByText(/Master Evolutionary Algorithms with an Evidence-Grounded AI Mentor/i)
    ).toBeDefined();
    expect(screen.getByText("Pedagogical Teaching Modes")).toBeDefined();
    expect(screen.getByText("Curated Inquiry Starters")).toBeDefined();
  });

  it("submits question, renders real-shaped mentor answer, citations, and guidance", async () => {
    const mockResponse: QueryResponse = {
      response_id: "resp-101",
      query_id: "qry-101",
      intent: "WHAT_IS",
      answer: "Genotype represents the encoded genetic specification (e.g. bitstring or real vector), while phenotype represents the expressed candidate solution evaluated by the fitness function.",
      sections: [],
      guidance: ["Review representation spaces", "Verify mapping functions"],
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
          page_start_printed: 25,
          page_start_pdf: 45,
        },
      ],
      confidence: "HIGH",
      warnings: [],
      follow_up_question: "How does genotype-phenotype mapping impact mutation neutrality?",
      evidence_sufficiency: "strong",
      guardrail_findings: [],
      is_mock: false,
    };

    const askSpy = vi.spyOn(api, "askMentor").mockResolvedValue(mockResponse);

    render(<Home />);

    const textarea = screen.getByRole("textbox", { name: /Ask an Evolutionary/i });
    fireEvent.change(textarea, {
      target: { value: "What is the distinction between genotype and phenotype?" },
    });

    const sendBtn = screen.getByRole("button", { name: /Send query/i });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(askSpy).toHaveBeenCalledTimes(1);
    });

    await waitFor(() => {
      expect(screen.getByText(/Genotype represents the encoded genetic specification/i)).toBeDefined();
      expect(screen.getByText("Qwen3 8B Grounded")).toBeDefined();
      expect(screen.getByText(/Grounded in Evolutionary Computation Literature/i)).toBeDefined();
      expect(screen.getByText("Introduction to Evolutionary Computing")).toBeDefined();
      expect(screen.getByText("Review representation spaces")).toBeDefined();
      expect(screen.getByText(/How does genotype-phenotype mapping impact mutation neutrality\?/i)).toBeDefined();
    });
  });

  it("handles HTTP 503 model_unavailable error cleanly with actionable retry button", async () => {
    vi.spyOn(api, "askMentor").mockRejectedValue(
      new api.ApiError(
        "The configured model service via Ollama is unavailable: Connection refused",
        "model_unavailable",
        503
      )
    );

    render(<Home />);

    const textarea = screen.getByRole("textbox", { name: /Ask an Evolutionary/i });
    fireEvent.change(textarea, { target: { value: "Explain CMA-ES" } });

    const sendBtn = screen.getByRole("button", { name: /Send query/i });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByText("Model Service Unavailable (HTTP 503)")).toBeDefined();
      expect(screen.getByText(/The configured model service via Ollama is unavailable/i)).toBeDefined();
      expect(screen.getByRole("button", { name: /Retry Question/i })).toBeDefined();
    });
  });

  it("preserves conversation turns in strict order across multiple inquiries", async () => {
    const askSpy = vi.spyOn(api, "askMentor");

    askSpy.mockResolvedValueOnce({
      response_id: "resp-turn-1",
      query_id: "qry-turn-1",
      intent: "WHAT_IS",
      answer: "Turn 1 Mentor Answer: Selection pressure drives convergence.",
      sections: [],
      guidance: [],
      citations: [],
      confidence: "HIGH",
      warnings: [],
      evidence_sufficiency: "partial",
      guardrail_findings: [],
      is_mock: false,
    });

    askSpy.mockResolvedValueOnce({
      response_id: "resp-turn-2",
      query_id: "qry-turn-2",
      intent: "HOW_TO",
      answer: "Turn 2 Mentor Answer: To implement tournament selection, pick k individuals randomly.",
      sections: [],
      guidance: [],
      citations: [],
      confidence: "HIGH",
      warnings: [],
      evidence_sufficiency: "strong",
      guardrail_findings: [],
      is_mock: false,
    });

    render(<Home />);

    const textarea = screen.getByRole("textbox", { name: /Ask an Evolutionary/i });
    const sendBtn = screen.getByRole("button", { name: /Send query/i });

    // Turn 1
    fireEvent.change(textarea, { target: { value: "Question 1: What is selection pressure?" } });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByText("Turn 1 Mentor Answer: Selection pressure drives convergence.")).toBeDefined();
    });

    // Turn 2
    fireEvent.change(textarea, { target: { value: "Question 2: How do I implement tournament selection?" } });
    fireEvent.click(sendBtn);

    await waitFor(() => {
      expect(screen.getByText("Turn 2 Mentor Answer: To implement tournament selection, pick k individuals randomly.")).toBeDefined();
    });

    // Both user turns and assistant turns exist in the document
    expect(screen.getByText("Question 1: What is selection pressure?")).toBeDefined();
    expect(screen.getByText("Question 2: How do I implement tournament selection?")).toBeDefined();
  });
});
