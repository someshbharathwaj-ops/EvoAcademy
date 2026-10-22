"use client";

import React, { useState, useMemo } from "react";
import {
  User,
  BookOpen,
  CheckCircle,
  Copy,
  Check,
  ThumbsUp,
  ThumbsDown,
  AlertTriangle,
  Lightbulb,
  Cpu,
} from "lucide-react";
import { ChatMessage, CitationResponse, ResponseSection } from "@/types/mentor";
import { MarkdownRenderer } from "../response/MarkdownRenderer";
import { EvidenceStatusBanner } from "../response/EvidenceStatusBanner";
import { WarningDetailsPopover } from "../response/WarningDetailsPopover";
import { CodeBlock } from "../code/CodeBlock";
import { submitFeedback } from "@/lib/api";
import { actionStepToQuestion } from "@/lib/utils";

interface MessageItemProps {
  message: ChatMessage;
  onOpenCitation: (citation: CitationResponse) => void;
  onRetry?: () => void;
  onSelectInquiry?: (inquiry: string) => void;
  onSelectActionStep?: (question: string) => void;
}

export const MessageItem: React.FC<MessageItemProps> = ({
  message,
  onOpenCitation,
  onRetry,
  onSelectInquiry,
  onSelectActionStep,
}) => {
  const isUser = message.role === "user";
  const response = message.queryResponse;

  const [copied, setCopied] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState<"helpful" | "unhelpful" | null>(null);
  const [feedbackLoading, setFeedbackLoading] = useState(false);

  // Defensive check: if response.answer accidentally contains raw JSON, extract answer content & sections
  const { cleanAnswer, displaySections }: { cleanAnswer: string; displaySections: ResponseSection[] } = useMemo(() => {
    if (!response?.answer) return { cleanAnswer: "", displaySections: (response?.sections || []) as ResponseSection[] };
    const raw = response.answer.trim();
    if (raw.startsWith("{") && (raw.includes('"answer"') || raw.includes('"sections"'))) {
      try {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          const ans = typeof parsed.answer === "string" ? parsed.answer : "";
          const parsedSecs = Array.isArray(parsed.sections) ? parsed.sections : [];
          const combinedSecs =
            response.sections && response.sections.length > 0
              ? response.sections
              : parsedSecs.filter((s: any) => s && s.title && s.content);
          if (ans) {
            return { cleanAnswer: ans, displaySections: combinedSecs };
          }
        }
      } catch {
        // Truncated or malformed JSON string inside answer: extract via regex
        const ansMatch =
          raw.match(/"answer"\s*:\s*"((?:[^"\\]|\\.)*)"/) ||
          raw.match(/"answer"\s*:\s*"([\s\S]*?)(?="\s*,\s*"[a-zA-Z_]+"|\s*"sections"|\Z)/);
        if (ansMatch && ansMatch[1]) {
          const extractedAns = ansMatch[1]
            .replace(/\\"/g, '"')
            .replace(/\\n/g, "\n")
            .replace(/\\t/g, "\t")
            .trim();

          let secs = response.sections || [];
          if (!secs || secs.length === 0) {
            const secMatches = Array.from(
              raw.matchAll(/\{\s*"title"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,\s*"content"\s*:\s*"((?:[^"\\]|\\.)*)/g)
            );
            if (secMatches.length > 0) {
              secs = secMatches
                .map((m) => ({
                  title: m[1].replace(/\\"/g, '"').replace(/\\n/g, "\n").trim(),
                  content: m[2]
                    .replace(/\\"/g, '"')
                    .replace(/\\n/g, "\n")
                    .replace(/["\r\n\t ]+$/, "")
                    .trim(),
                }))
                .filter((s) => s.title || s.content);
            }
          }
          return { cleanAnswer: extractedAns, displaySections: secs };
        }
      }
    }
    return { cleanAnswer: response.answer, displaySections: response?.sections || [] };
  }, [response?.answer, response?.sections]);

  const handleCopyAnswer = async () => {
    if (!cleanAnswer) return;
    try {
      await navigator.clipboard.writeText(cleanAnswer);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  const handleFeedback = async (helpful: boolean) => {
    if (!response || feedbackSent || feedbackLoading) return;
    setFeedbackLoading(true);
    try {
      await submitFeedback({
        query_id: response.query_id,
        helpful,
        rating: helpful ? 5 : 2,
        comments: helpful ? "Helpful student response" : "Needs pedagogical improvement",
        conversation_id: message.queryRequest?.conversation_id,
      });
      setFeedbackSent(helpful ? "helpful" : "unhelpful");
    } catch {
      // Failed silently for non-intrusive feedback
    } finally {
      setFeedbackLoading(false);
    }
  };

  if (isUser) {
    return (
      <div className="flex justify-end my-3 animate-in fade-in duration-150">
        <div className="flex items-start gap-2.5 max-w-[85%] md:max-w-[75%]">
          <div className="bg-slate-100 border border-slate-200 rounded-lg p-3.5 text-slate-900 shadow-xs">
            <div className="flex items-center justify-between gap-3 mb-1 text-[11px] text-slate-500">
              <span className="font-semibold text-slate-700">Learner Inquiry</span>
              <div className="flex items-center gap-1.5 font-mono">
                {message.queryRequest?.difficulty_level && (
                  <span className="px-1.5 py-0.2 rounded bg-white border border-slate-200 text-slate-600 text-[10px] uppercase">
                    {message.queryRequest.difficulty_level}
                  </span>
                )}
                <span>{message.timestamp}</span>
              </div>
            </div>
            <p className="text-sm leading-relaxed whitespace-pre-wrap">
              {message.content}
            </p>
          </div>

          <div className="h-7 w-7 rounded-full bg-white border border-slate-300 flex items-center justify-center text-slate-600 shrink-0 mt-1 shadow-xs">
            <User className="h-3.5 w-3.5" />
          </div>
        </div>
      </div>
    );
  }

  // Mentor Assistant Message
  return (
    <div className="flex justify-start my-3 animate-in fade-in duration-150">
      <div className="flex items-start gap-2.5 w-full max-w-full md:max-w-[95%] lg:max-w-[92%]">
        {/* Mentor Avatar */}
        <div className="h-7 w-7 rounded-md bg-white border border-slate-300 flex items-center justify-center text-slate-700 shrink-0 mt-1 shadow-xs">
          <BookOpen className="h-3.5 w-3.5 stroke-[2]" />
        </div>

        {/* Content Card */}
        <div className="flex-1 bg-white border border-slate-200 rounded-lg p-4 sm:p-5 text-slate-900 shadow-xs overflow-hidden">
          {/* Header Metadata Bar */}
          {response && (
            <div className="flex flex-wrap items-center justify-between gap-2 pb-2.5 mb-3 border-b border-slate-150 text-xs">
              <div className="flex flex-wrap items-center gap-2">
                {/* Intent Badge */}
                <span className="px-2 py-0.5 rounded font-mono text-[11px] font-medium bg-slate-100 text-slate-700 border border-slate-200">
                  {response.intent}
                </span>

                {/* Model Badge */}
                <span
                  className="flex items-center gap-1 px-2 py-0.5 rounded font-mono text-[10px] font-medium border bg-slate-50 text-slate-700 border-slate-200"
                  title={
                    response.is_mock
                      ? "Generated via deterministic baseline surrogate"
                      : "Generated via local Qwen3 8B model through Ollama"
                  }
                >
                  <Cpu className="h-3 w-3 text-slate-500" />
                  {response.is_mock ? "Mock Baseline" : "Qwen3 8B Grounded"}
                </span>

                {/* Confidence Badge */}
                <span className="text-[11px] text-slate-500 font-mono">
                  Conf: <span className="text-slate-800 font-medium">{response.confidence}</span>
                </span>

                {/* Compact Interactive Warning Popover */}
                {response.warnings && response.warnings.length > 0 && (
                  <WarningDetailsPopover warnings={response.warnings} />
                )}
              </div>

              <span className="text-[11px] text-slate-400 font-mono">
                {message.timestamp}
              </span>
            </div>
          )}

          {/* Evidence Sufficiency Status Banner */}
          {response && (
            <div className="mb-3">
              <EvidenceStatusBanner
                status={response.evidence_sufficiency}
                citationCount={response.citations?.length || 0}
              />
            </div>
          )}

          {/* Error Message Case */}
          {message.isError && (
            <div className="p-3.5 rounded-md bg-rose-50 border border-rose-200 text-rose-900 text-xs space-y-2">
              <div className="flex items-center gap-2 font-semibold text-rose-800">
                <AlertTriangle className="h-4 w-4" />
                <span>
                  {message.errorType === "model_unavailable"
                    ? "Model Service Unavailable (HTTP 503)"
                    : message.errorType === "timeout"
                    ? "Request Timed Out"
                    : "Backend Service Error"}
                </span>
              </div>
              <p className="text-[11px] leading-relaxed text-rose-800">
                {message.error || "An unexpected error occurred while communicating with the mentor backend."}
              </p>
              {onRetry && (
                <button
                  onClick={onRetry}
                  className="px-2.5 py-1 rounded bg-rose-700 hover:bg-rose-800 text-white font-medium text-[11px] transition-colors"
                  type="button"
                >
                  Retry Question
                </button>
              )}
            </div>
          )}

          {/* Main Answer Content */}
          {cleanAnswer && (
            <div className="mt-1">
              <MarkdownRenderer content={cleanAnswer} />
            </div>
          )}

          {/* Structured Pedagogical Sections if provided separately */}
          {displaySections && displaySections.length > 0 && (
            <div className="mt-3.5 space-y-2.5 pt-3 border-t border-slate-150">
              {displaySections.map((sec: ResponseSection, sIdx: number) => (
                <div key={sIdx} className="bg-slate-50 border border-slate-200 rounded-md p-3">
                  <h4 className="text-xs font-semibold text-slate-800 mb-1 tracking-wide">
                    {sec.title}
                  </h4>
                  <div className="text-xs text-slate-700">
                    <MarkdownRenderer content={sec.content} />
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Synthesized Pseudocode / Code Block */}
          {response?.code && (
            <div className="mt-3">
              <CodeBlock code={response.code} title="Algorithmic Pseudocode" />
            </div>
          )}

          {/* Actionable Guidance Steps */}
          {response?.guidance && response.guidance.length > 0 && (
            <div className="mt-3.5 p-3 rounded-md bg-slate-50 border border-slate-200">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-800 mb-2">
                <CheckCircle className="h-3.5 w-3.5 text-blue-700" />
                <span>Guided Action Steps:</span>
              </div>
              <ul className="space-y-1 text-xs text-slate-700 list-disc pl-5">
                {response.guidance.map((step, idx) => (
                  <li key={idx} className="leading-snug">
                    {onSelectActionStep ? (
                      <button
                        type="button"
                        onClick={() => onSelectActionStep(actionStepToQuestion(step))}
                        className="text-left text-slate-700 hover:text-blue-700 hover:underline focus:outline-none focus:ring-1 focus:ring-blue-500 rounded-xs cursor-pointer transition-colors"
                        title="Click to formulate a follow-up question about this step"
                        aria-label={`Ask about step: ${step}`}
                      >
                        {step}
                      </button>
                    ) : (
                      step
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Socratic Follow-Up Question */}
          {(() => {
            const followUp = response?.follow_up_question;
            if (!followUp) return null;
            return (
              <div className="mt-3.5 p-3 rounded-md bg-blue-50/50 border border-blue-200/80 text-xs text-slate-800">
                <div className="flex items-center gap-1.5 font-semibold text-blue-900 mb-1">
                  <Lightbulb className="h-3.5 w-3.5 text-amber-600" />
                  <span>Socratic Follow-up Inquiry:</span>
                </div>
                {onSelectInquiry ? (
                  <button
                    type="button"
                    onClick={() => onSelectInquiry(followUp)}
                    className="w-full text-left italic text-slate-700 hover:text-blue-800 hover:underline focus:outline-none focus:ring-1 focus:ring-blue-500 rounded-xs cursor-pointer transition-colors leading-relaxed"
                    title="Click to explore this Socratic inquiry in the question input"
                    aria-label={`Explore inquiry: ${followUp}`}
                  >
                    "{followUp}"
                  </button>
                ) : (
                  <p className="italic text-slate-700 leading-relaxed">
                    "{followUp}"
                  </p>
                )}
              </div>
            );
          })()}

          {/* Citations Footer Chips */}
          {response?.citations && response.citations.length > 0 && (
            <div className="mt-3.5 pt-3 border-t border-slate-150">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-800 mb-2">
                <BookOpen className="h-3.5 w-3.5 text-slate-600" />
                <span>Verified Literature Citations ({response.citations.length}):</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {response.citations.map((c, cIdx) => (
                  <button
                    key={cIdx}
                    onClick={() => onOpenCitation(c)}
                    className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-md bg-white hover:bg-slate-50 border border-slate-200 hover:border-slate-300 text-xs text-slate-800 transition-colors text-left shadow-2xs group"
                    type="button"
                    title={`Click to view provenance for ${c.title || c.source_id}`}
                  >
                    <BookOpen className="h-3 w-3 text-blue-700" />
                    <span className="font-medium truncate max-w-[220px]">
                      {c.title || c.source_id}
                    </span>
                    <span className="text-[10px] font-mono text-slate-500">
                      [{cIdx + 1}]
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Card Actions Footer: Copy + Feedback */}
          {response && (
            <div className="flex items-center justify-between pt-2.5 mt-3.5 border-t border-slate-150 text-xs text-slate-500">
              <button
                onClick={handleCopyAnswer}
                className="flex items-center gap-1 text-[11px] hover:text-slate-800 transition-colors"
                type="button"
                aria-label="Copy mentor answer"
              >
                {copied ? (
                  <>
                    <Check className="h-3 w-3 text-emerald-600" />
                    <span className="text-emerald-700 font-medium">Answer Copied</span>
                  </>
                ) : (
                  <>
                    <Copy className="h-3 w-3" />
                    <span>Copy Answer</span>
                  </>
                )}
              </button>

              <div className="flex items-center gap-2">
                <span className="text-[11px] text-slate-500">
                  Helpful response?
                </span>
                <button
                  onClick={() => handleFeedback(true)}
                  disabled={feedbackLoading || feedbackSent !== null}
                  className={`p-1 rounded hover:bg-slate-100 transition-colors ${
                    feedbackSent === "helpful"
                      ? "text-emerald-600"
                      : "text-slate-400 hover:text-slate-700"
                  }`}
                  aria-label="Mark response as helpful"
                  type="button"
                >
                  <ThumbsUp className="h-3.5 w-3.5" />
                </button>
                <button
                  onClick={() => handleFeedback(false)}
                  disabled={feedbackLoading || feedbackSent !== null}
                  className={`p-1 rounded hover:bg-slate-100 transition-colors ${
                    feedbackSent === "unhelpful"
                      ? "text-rose-600"
                      : "text-slate-400 hover:text-slate-700"
                  }`}
                  aria-label="Mark response as unhelpful"
                  type="button"
                >
                  <ThumbsDown className="h-3.5 w-3.5" />
                </button>
                {feedbackSent && (
                  <span className="text-[10px] font-mono text-emerald-700 ml-1">
                    Thanks!
                  </span>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
