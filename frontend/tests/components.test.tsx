import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { CitationDrawer } from "@/components/citations/CitationDrawer";
import { EvidenceStatusBanner } from "@/components/response/EvidenceStatusBanner";
import { TeachingModeSelector } from "@/components/chat/TeachingModeSelector";
import { CodeBlock } from "@/components/code/CodeBlock";
import { MarkdownRenderer } from "@/components/response/MarkdownRenderer";
import { QuestionComposer } from "@/components/chat/QuestionComposer";
import { ExamplePrompts } from "@/components/chat/ExamplePrompts";
import { CitationResponse } from "@/types/mentor";

describe("Frontend Component Suite", () => {
  it("CitationDrawer renders only supplied metadata and distinguishes PDF vs printed pages", () => {
    const citation: CitationResponse = {
      source_id: "eiben_smith_2015_ch03",
      title: "Introduction to Evolutionary Computing",
      authors: ["A.E. Eiben", "J.E. Smith"],
      year: 2015,
      source_type: "textbook",
      formatted_citation: "Eiben, A. E., & Smith, J. E. (2015). Introduction to Evolutionary Computing. Springer.",
      confidence: 1.0,
      chunk_id: "eiben_smith_2015_ch03_0001",
      section: "Chapter 3: What Is an Evolutionary Algorithm?",
      relevant_text: "An evolutionary algorithm maintains a population of candidate solutions...",
      page_start_printed: 25,
      page_end_printed: 28,
      page_start_pdf: 45,
      page_end_pdf: 48,
    };

    render(
      <CitationDrawer citation={citation} isOpen={true} onClose={vi.fn()} />
    );

    expect(screen.getByText("Introduction to Evolutionary Computing")).toBeDefined();
    expect(screen.getByText("A.E. Eiben, J.E. Smith")).toBeDefined();
    expect(screen.getByText("Chapter 3: What Is an Evolutionary Algorithm?")).toBeDefined();
    // Provenance page check:
    expect(screen.getByText("pp. 25–28 • PDF pp. 45–48")).toBeDefined();
    expect(screen.getByText(/An evolutionary algorithm maintains a population/)).toBeDefined();
  });

  it("CitationDrawer does not render when isOpen is false", () => {
    const citation: CitationResponse = {
      source_id: "test",
      formatted_citation: "test",
      confidence: 1.0,
      authors: [],
    };

    const { container } = render(
      <CitationDrawer citation={citation} isOpen={false} onClose={vi.fn()} />
    );
    expect(container.firstChild).toBeNull();
  });

  it("EvidenceStatusBanner renders sufficient, partial, and insufficient states accurately", () => {
    const { rerender } = render(
      <EvidenceStatusBanner status="strong" citationCount={2} />
    );
    expect(screen.getByText(/Grounded in Evolutionary Computation Literature \(2 verified sources\)/)).toBeDefined();

    rerender(<EvidenceStatusBanner status="partial" citationCount={1} />);
    expect(screen.getByText("Partial Literature Support")).toBeDefined();

    rerender(<EvidenceStatusBanner status="none" citationCount={0} />);
    expect(screen.getByText("Insufficient Corpus Grounding")).toBeDefined();
  });

  it("TeachingModeSelector displays all four pedagogical modes", () => {
    render(<TeachingModeSelector lastDetectedIntent="CAN_I_USE" />);

    expect(screen.getByText("What Is")).toBeDefined();
    expect(screen.getByText("Can I Use")).toBeDefined();
    expect(screen.getByText("How To")).toBeDefined();
    expect(screen.getByText("Code Help")).toBeDefined();
    expect(screen.getByText("CAN_I_USE")).toBeDefined();
  });

  it("CodeBlock renders code snippet and handles copy action", async () => {
    // Mock navigator.clipboard
    const writeTextMock = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, {
      clipboard: { writeText: writeTextMock },
    });

    render(<CodeBlock code="def mutate(ind): pass" language="python" title="Mutation Operator" />);

    expect(screen.getByText("def mutate(ind): pass")).toBeDefined();
    expect(screen.getByText("Mutation Operator")).toBeDefined();

    const copyBtn = screen.getByRole("button", { name: /Copy code block/i });
    fireEvent.click(copyBtn);

    expect(writeTextMock).toHaveBeenCalledWith("def mutate(ind): pass");
  });

  it("MarkdownRenderer parses technical markdown, math notation, and code fences safely", () => {
    const content = `
### Evolutionary Dynamics
Evolutionary algorithms balance exploration and exploitation.
Here is inline math: $f(x) = x^2$
Here is display math:
$$
\\sigma_{t+1} = \\sigma_t \\cdot e^{\\tau}
$$
\`\`\`python
def evaluate(pop):
    return [fitness(x) for x in pop]
\`\`\`
- Selection Pressure
- Genetic Drift
`;

    render(<MarkdownRenderer content={content} />);

    expect(screen.getByText("Evolutionary Dynamics")).toBeDefined();
    expect(screen.getByText("f(x) = x^2")).toBeDefined();
    expect(screen.getByText(/\\sigma_{t\+1}/)).toBeDefined();
    expect(screen.getByText("Selection Pressure")).toBeDefined();
    expect(screen.getByText("Genetic Drift")).toBeDefined();
    expect(screen.getByText(/def evaluate\(pop\):/)).toBeDefined();
  });

  it("QuestionComposer rejects empty input and accepts valid question submission", () => {
    const submitMock = vi.fn();
    render(<QuestionComposer isLoading={false} onSubmit={submitMock} />);

    const sendBtn = screen.getByRole("button", { name: /Send query/i }) as HTMLButtonElement;
    expect(sendBtn.disabled).toBe(true);

    const textarea = screen.getByRole("textbox", { name: /Ask an Evolutionary/i });
    fireEvent.change(textarea, { target: { value: "How does NSGA-II work?" } });

    expect(sendBtn.disabled).toBe(false);
    fireEvent.click(sendBtn);

    expect(submitMock).toHaveBeenCalledWith("How does NSGA-II work?");
  });

  it("ExamplePrompts triggers question callback when an example card is clicked", () => {
    const selectMock = vi.fn();
    render(<ExamplePrompts onSelectPrompt={selectMock} />);

    const card = screen.getByText(/Walk me through the non-dominated sorting procedure in NSGA-II/i);
    fireEvent.click(card);

    expect(selectMock).toHaveBeenCalledWith(
      expect.stringContaining("NSGA-II")
    );
  });
});
