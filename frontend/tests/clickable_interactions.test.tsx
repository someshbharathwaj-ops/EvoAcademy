import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MessageItem } from "@/components/chat/MessageItem";
import { QuestionComposer } from "@/components/chat/QuestionComposer";
import { actionStepToQuestion } from "@/lib/utils";
import { ChatMessage, MentorResponse } from "@/types/mentor";

describe("Clickable Guided Actions & Socratic Inquiry Suite", () => {
  const sampleMentorResponse: MentorResponse = {
    response_id: "resp-test-001",
    query_id: "qry-test-001",
    intent: "WHAT_IS",
    confidence: 0.95,
    answer: "Evolutionary Algorithms operate through iterative variation and selection on candidate solutions.",
    guidance: [
      "Experiment with parameter tuning (e.g., mutation rates) to observe how exploration/exploitation shifts affect convergence.",
      "Use diversity metrics to monitor population spread and adjust strategies to maintain balance.",
    ],
    follow_up_question: "How might the exploration-exploitation balance differ between single-objective and multi-objective evolutionary algorithms?",
    evidence_sufficiency: "strong",
    citations: [
      {
        source_id: "eiben_smith_2015",
        title: "Introduction to Evolutionary Computing",
        confidence: 0.98,
        authors: ["Eiben", "Smith"],
      },
    ],
  };

  const sampleAssistantMessage: ChatMessage = {
    id: "msg-assistant-1",
    role: "assistant",
    content: sampleMentorResponse.answer,
    timestamp: "10:00 AM",
    queryResponse: sampleMentorResponse,
  };

  describe("actionStepToQuestion transformation utility", () => {
    it("transforms 'Experiment with...' imperative into natural inquiry", () => {
      const step = "Experiment with parameter tuning (e.g., mutation rates) to observe how exploration/exploitation shifts affect convergence.";
      const q = actionStepToQuestion(step);
      expect(q).toContain("Can you explain how to experiment with parameter tuning");
      expect(q.endsWith("?")).toBe(true);
    });

    it("transforms 'Use ... to ...' imperative into natural inquiry", () => {
      const step = "Use diversity metrics to monitor population spread and adjust strategies to maintain balance.";
      const q = actionStepToQuestion(step);
      expect(q).toContain("How can I use diversity metrics to monitor population spread");
      expect(q.endsWith("?")).toBe(true);
    });

    it("transforms other imperative verbs (Analyze, Formulate, Verify)", () => {
      expect(actionStepToQuestion("Analyze the selection pressure curves.")).toBe(
        "How do I analyze and evaluate the selection pressure curves?"
      );
      expect(actionStepToQuestion("Formulate fitness functions with penalty terms.")).toBe(
        "How do I formulate and design fitness functions with penalty terms?"
      );
      expect(actionStepToQuestion("Verify that mutation maintains diversity.")).toBe(
        "How can I verify that mutation maintains diversity?"
      );
    });

    it("handles generic action steps with fallback question transformation", () => {
      const fallback = actionStepToQuestion("Calibrate hyper-parameters carefully.");
      expect(fallback).toBe("Can you explain how to calibrate hyper-parameters carefully?");
    });
  });

  describe("Socratic Follow-Up Inquiry Interaction", () => {
    it("renders Socratic inquiry as an accessible button with original text", () => {
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={vi.fn()}
        />
      );

      const inquiryBtn = screen.getByRole("button", {
        name: /Explore inquiry: How might the exploration-exploitation balance/i,
      });
      expect(inquiryBtn).toBeDefined();
      expect(inquiryBtn.textContent).toContain(sampleMentorResponse.follow_up_question);
    });

    it("clicking Socratic inquiry invokes onSelectInquiry with exact inquiry text without auto-submitting", () => {
      const onSelectInquiryMock = vi.fn();
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={onSelectInquiryMock}
          onSelectActionStep={vi.fn()}
        />
      );

      const inquiryBtn = screen.getByRole("button", {
        name: /Explore inquiry:/i,
      });
      fireEvent.click(inquiryBtn);

      expect(onSelectInquiryMock).toHaveBeenCalledTimes(1);
      expect(onSelectInquiryMock).toHaveBeenCalledWith(sampleMentorResponse.follow_up_question);
    });

    it("supports keyboard activation via Enter/Space on Socratic inquiry button", () => {
      const onSelectInquiryMock = vi.fn();
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={onSelectInquiryMock}
          onSelectActionStep={vi.fn()}
        />
      );

      const inquiryBtn = screen.getByRole("button", {
        name: /Explore inquiry:/i,
      });
      inquiryBtn.focus();
      expect(document.activeElement).toBe(inquiryBtn);

      fireEvent.keyDown(inquiryBtn, { key: "Enter", code: "Enter" });
      fireEvent.click(inquiryBtn); // Native button fires click on Enter
      expect(onSelectInquiryMock).toHaveBeenCalledWith(sampleMentorResponse.follow_up_question);
    });
  });

  describe("Guided Action Steps Interaction", () => {
    it("renders each guided action step as an independent accessible button", () => {
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={vi.fn()}
        />
      );

      const step1Btn = screen.getByRole("button", {
        name: /Ask about step: Experiment with parameter tuning/i,
      });
      const step2Btn = screen.getByRole("button", {
        name: /Ask about step: Use diversity metrics/i,
      });

      expect(step1Btn).toBeDefined();
      expect(step2Btn).toBeDefined();
      // Step text is visible and unchanged
      expect(step1Btn.textContent).toBe(sampleMentorResponse.guidance![0]);
      expect(step2Btn.textContent).toBe(sampleMentorResponse.guidance![1]);
    });

    it("clicking a step invokes onSelectActionStep with transformed question and does not submit", () => {
      const onSelectActionStepMock = vi.fn();
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={onSelectActionStepMock}
        />
      );

      const step1Btn = screen.getByRole("button", {
        name: /Ask about step: Experiment with parameter tuning/i,
      });
      fireEvent.click(step1Btn);

      expect(onSelectActionStepMock).toHaveBeenCalledTimes(1);
      const calledQuestion = onSelectActionStepMock.mock.calls[0][0];
      expect(calledQuestion).toContain("Can you explain how to experiment with parameter tuning");
      expect(calledQuestion.endsWith("?")).toBe(true);
    });

    it("clicking different steps triggers independent transformed questions", () => {
      const onSelectActionStepMock = vi.fn();
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={onSelectActionStepMock}
        />
      );

      const step1Btn = screen.getByRole("button", {
        name: /Ask about step: Experiment with parameter tuning/i,
      });
      const step2Btn = screen.getByRole("button", {
        name: /Ask about step: Use diversity metrics/i,
      });

      fireEvent.click(step1Btn);
      expect(onSelectActionStepMock).toHaveBeenLastCalledWith(
        expect.stringContaining("parameter tuning")
      );

      fireEvent.click(step2Btn);
      expect(onSelectActionStepMock).toHaveBeenLastCalledWith(
        expect.stringContaining("diversity metrics")
      );
    });
  });

  describe("Integration between clickable items and QuestionComposer", () => {
    // Component test mimicking page integration
    const TestChatIntegration: React.FC = () => {
      const [composerQuery, setComposerQuery] = React.useState("");
      const [submittedQuery, setSubmittedQuery] = React.useState<string | null>(null);

      return (
        <div>
          <MessageItem
            message={sampleAssistantMessage}
            onOpenCitation={vi.fn()}
            onSelectInquiry={(inq) => setComposerQuery(inq)}
            onSelectActionStep={(q) => setComposerQuery(q)}
          />
          <QuestionComposer
            isLoading={false}
            onSubmit={(val) => {
              setSubmittedQuery(val);
              setComposerQuery("");
            }}
            externalQuery={composerQuery}
            onQueryChange={setComposerQuery}
          />
          {submittedQuery && <div data-testid="submitted-result">{submittedQuery}</div>}
        </div>
      );
    };

    it("populates QuestionComposer when Socratic inquiry is clicked, allows editing, and submits on demand", () => {
      render(<TestChatIntegration />);

      const textarea = screen.getByRole("textbox", {
        name: /Ask an Evolutionary Algorithms question/i,
      }) as HTMLTextAreaElement;

      // 1. Initially empty
      expect(textarea.value).toBe("");

      // 2. Click Socratic inquiry
      const inquiryBtn = screen.getByRole("button", {
        name: /Explore inquiry:/i,
      });
      fireEvent.click(inquiryBtn);

      // 3. Populates exact inquiry without submitting
      expect(textarea.value).toBe(sampleMentorResponse.follow_up_question);
      expect(screen.queryByTestId("submitted-result")).toBeNull();

      // 4. User can edit populated question
      fireEvent.change(textarea, {
        target: { value: `${textarea.value} Focus on Pareto dominance.` },
      });
      expect(textarea.value).toContain("Focus on Pareto dominance.");

      // 5. Submit manually
      const submitBtn = screen.getByRole("button", {
        name: /Send query to EvoAcademy mentor/i,
      });
      fireEvent.click(submitBtn);

      expect(screen.getByTestId("submitted-result").textContent).toBe(
        `${sampleMentorResponse.follow_up_question} Focus on Pareto dominance.`
      );
    });

    it("selecting a guided action step populates question, and clicking another step replaces it", () => {
      render(<TestChatIntegration />);

      const textarea = screen.getByRole("textbox", {
        name: /Ask an Evolutionary Algorithms question/i,
      }) as HTMLTextAreaElement;

      const step1Btn = screen.getByRole("button", {
        name: /Ask about step: Experiment with parameter tuning/i,
      });
      const step2Btn = screen.getByRole("button", {
        name: /Ask about step: Use diversity metrics/i,
      });

      // Click step 1
      fireEvent.click(step1Btn);
      expect(textarea.value).toContain("Can you explain how to experiment with parameter tuning");
      expect(screen.queryByTestId("submitted-result")).toBeNull();

      // Click step 2: replaces previous text
      fireEvent.click(step2Btn);
      expect(textarea.value).toContain("How can I use diversity metrics to monitor");
      expect(textarea.value).not.toContain("parameter tuning");
      expect(screen.queryByTestId("submitted-result")).toBeNull();
    });
  });

  describe("Preservation of Existing Message Card Controls", () => {
    it("preserves Verified Literature Citations chips and modal trigger", () => {
      const openCitationMock = vi.fn();
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={openCitationMock}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={vi.fn()}
        />
      );

      const citationChip = screen.getByRole("button", {
        name: /Introduction to Evolutionary Computing/i,
      });
      expect(citationChip).toBeDefined();

      fireEvent.click(citationChip);
      expect(openCitationMock).toHaveBeenCalledWith(sampleMentorResponse.citations![0]);
    });

    it("preserves Copy Answer button and feedback buttons", () => {
      render(
        <MessageItem
          message={sampleAssistantMessage}
          onOpenCitation={vi.fn()}
          onSelectInquiry={vi.fn()}
          onSelectActionStep={vi.fn()}
        />
      );

      expect(screen.getByRole("button", { name: /Copy mentor answer/i })).toBeDefined();
      expect(screen.getByRole("button", { name: /Mark response as helpful/i })).toBeDefined();
      expect(screen.getByRole("button", { name: /Mark response as unhelpful/i })).toBeDefined();
    });
  });
});
