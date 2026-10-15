"use client";

import React, { useState, useMemo } from "react";
import {
  User,
  Sparkles,
  BookOpen,
  CheckCircle,
  Copy,
  Check,
  ThumbsUp,
  ThumbsDown,
  HelpCircle,
  AlertTriangle,
  Lightbulb,
  Cpu,
} from "lucide-react";
import { ChatMessage, CitationResponse } from "@/types/mentor";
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
  const { cleanAnswer, displaySections } = useMemo(() => {
    if (!response?.answer) return { cleanAnswer: "", displaySections: response?.sections || [] };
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
          raw.match(/"answer"\s*:\s*"(.*?)(?="\s*,\s*"[a-zA-Z_]+"|\s*"sections"|\Z)/s);
        if (ansMatch && ansMatch[1]) {
          const extractedAns = ansMatch[1]
            .replace(/\\"/g, '"')
            .replace(/\\n/g, "\n")
            .replace(/\\t/g, "\t")
            .trim();

          let secs = response.sections || [];
          if (!secs || secs.length === 0) {
            const secMatches = Array.from(
              raw.matchAll(/\{\s*"title"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,\s*"content"\s*:\s*"((?:[^"\\]|\\.)*)/gs)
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
      <div className="flex justify-end my-4 animate-in fade-in duration-150">
        <div className="flex items-start gap-3 max-w-[85%] md:max-w-[75%]">
          <div className="bg-slate-800 border border-slate-700/80 rounded-2xl rounded-tr-sm p-4 text-slate-100 shadow-md">
            <div className="flex items-center justify-between gap-2 mb-1 text-[11px] text-slate-400">
              <span className="font-semibold text-slate-300">Learner Inquiry</span>
              <div className="flex items-center gap-1.5 font-mono">
                {message.queryRequest?.difficulty_level && (
                  <span className="px-1.5 py-0.2 rounded bg-slate-700 text-slate-300 text-[10px] uppercase">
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

          <div className="h-8 w-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300 shrink-0 mt-1 shadow-sm">
            <User className="h-4 w-4" />
          </div>
        </div>
      </div>
    );
  }

  // Mentor Assistant Message
  return (
    <div className="flex justify-start my-4 animate-in fade-in duration-200">
      <div className="flex items-start gap-3 w-full max-w-full md:max-w-[95%] lg:max-w-[90%]">
        {/* Mentor Avatar */}
        <div className="h-8 w-8 rounded-lg bg-slate-900 border border-slate-700 flex items-center justify-center text-slate-300 shrink-0 mt-1 shadow-sm">
          <BookOpen className="h-4 w-4 stroke-[2]" />
        </div>

        {/* Content Card */}
        <div className="flex-1 bg-slate-900/80 border border-slate-800 rounded-xl p-4 sm:p-5 text-slate-200 shadow-sm overflow-hidden">
          {/* Header Metadata Bar */}
          {response && (
            <div className="flex flex-wrap items-center justify-between gap-2 pb-3 mb-3 border-b border-slate-800/80 text-xs">
              <div className="flex flex-wrap items-center gap-2">
                {/* Intent Badge */}
                <span className="px-2 py-0.5 rounded font-mono text-[11px] font-medium bg-slate-800 text-slate-200 border border-slate-700">
                  {response.intent}
                </span>

                {/* Model Badge */}
                <span
                  className={`flex items-center gap-1 px-2 py-0.5 rounded font-mono text-[10px] font-medium border ${
                    response.is_mock
                      ? "bg-slate-800 text-slate-400 border-slate-700"
                      : "bg-slate-800 text-emerald-300 border-slate-700"
                  }`}
                  title={
                    response.is_mock
                      ? "Generated via deterministic baseline surrogate"
                      : "Generated via local Qwen3 8B model through Ollama"
                  }
                >
                  <Cpu className="h-3 w-3" />
                  {response.is_mock ? "Mock Baseline" : "Qwen3 8B Grounded"}
                </span>

                {/* Confidence Badge */}
                <span className="text-[11px] text-slate-400 font-mono">
                  Conf: <span className="text-slate-300">{response.confidence}</span>
                </span>

                {/* Compact Interactive Warning Popover */}
                {response.warnings && response.warnings.length > 0 && (
                  <WarningDetailsPopover warnings={response.warnings} />
                )}
              </div>

              <span className="text-[11px] text-slate-500 font-mono">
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
            <div className="p-3.5 rounded-xl bg-rose-950/40 border border-rose-800/60 text-rose-200 text-xs space-y-2">
              <div className="flex items-center gap-2 font-semibold text-rose-300">
                <AlertTriangle className="h-4 w-4" />
                <span>
                  {message.errorType === "model_unavailable"
                    ? "Model Service Unavailable (HTTP 503)"
                    : message.errorType === "timeout"
                    ? "Request Timed Out"
                    : "Backend Service Error"}
                </span>
              </div>
              <p className="text-[11px] leading-relaxed text-rose-300/90">
                {message.error || "An unexpected error occurred while communicating with the mentor backend."}
              </p>
              {onRetry && (
                <button
                  onClick={onRetry}
                  className="px-3 py-1 rounded bg-rose-900/80 hover:bg-rose-800 text-rose-100 font-medium text-[11px] transition-colors"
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
            <div className="mt-4 space-y-3 pt-3 border-t border-slate-800/60">
              {displaySections.map((sec, sIdx) => (
                <div key={sIdx} className="bg-slate-950/40 border border-slate-800 rounded-xl p-3.5">
                  <h4 className="text-xs font-semibold text-cyan-300 mb-1.5">
                    {sec.title}
                  </h4>
                  <div className="text-xs text-slate-300">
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
            <div className="mt-4 p-3 rounded-xl bg-slate-950/50 border border-slate-800/80">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-2">
                <CheckCircle className="h-3.5 w-3.5 text-cyan-400" />
                <span>Guided Action Steps:</span>
              </div>
              <ul className="space-y-1 text-xs text-slate-300 list-disc pl-5">
                {response.guidance.map((step, idx) => (
                  <li key={idx} className="leading-snug">
                    {onSelectActionStep ? (
                      <button
                        type="button"
                        onClick={() => onSelectActionStep(actionStepToQuestion(step))}
                        className="text-left text-slate-300 hover:text-cyan-300 hover:underline focus:outline-none focus:ring-1 focus:ring-cyan-500/50 rounded-sm cursor-pointer transition-colors"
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
          {response?.follow_up_question && (
            <div className="mt-4 p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/90 text-xs text-slate-300">
              <div className="flex items-center gap-1.5 font-semibold text-slate-200 mb-1">
                <Lightbulb className="h-3.5 w-3.5 text-amber-400" />
                <span>Socratic Follow-up Inquiry:</span>
              </div>
              {onSelectInquiry ? (
                <button
                  type="button"
                  onClick={() => onSelectInquiry(response.follow_up_question)}
                  className="w-full text-left italic text-slate-400 hover:text-cyan-300 hover:underline focus:outline-none focus:ring-1 focus:ring-cyan-500/50 rounded-sm cursor-pointer transition-colors leading-relaxed"
                  title="Click to explore this Socratic inquiry in the question input"
                  aria-label={`Explore inquiry: ${response.follow_up_question}`}
                >
                  "{response.follow_up_question}"
                </button>
              ) : (
                <p className="italic text-slate-400 leading-relaxed">
                  "{response.follow_up_question}"
                </p>
              )}
            </div>
          )}


          {/* Citations Footer Chips */}
          {response?.citations && response.citations.length > 0 && (
            <div className="mt-4 pt-3 border-t border-slate-800/80">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-2">
                <BookOpen className="h-3.5 w-3.5 text-slate-400" />
                <span>Verified Literature Citations ({response.citations.length}):</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {response.citations.map((c, cIdx) => (
                  <button
                    key={cIdx}
                    onClick={() => onOpenCitation(c)}
                    className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-slate-950 hover:bg-slate-800 border border-slate-700/80 hover:border-slate-500 text-xs text-slate-200 transition-all text-left shadow-sm group"
                    type="button"
                    title={`Click to view provenance for ${c.title || c.source_id}`}
                  >
                    <BookOpen className="h-3 w-3 text-cyan-400 group-hover:scale-110 transition-transform" />
                    <span className="font-medium truncate max-w-[220px]">
                      {c.title || c.source_id}
                    </span>
                    <span className="text-[10px] font-mono text-slate-400">
                      [{cIdx + 1}]
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Card Actions Footer: Copy + Feedback */}
          {response && (
            <div className="flex items-center justify-between pt-3 mt-4 border-t border-slate-800/70 text-xs text-slate-400">
              <button
                onClick={handleCopyAnswer}
                className="flex items-center gap-1 text-[11px] hover:text-slate-200 transition-colors"
                type="button"
                aria-label="Copy mentor answer"
              >
                {copied ? (
                  <>
                    <Check className="h-3 w-3 text-emerald-400" />
                    <span className="text-emerald-300">Answer Copied</span>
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
                  className={`p-1 rounded hover:bg-slate-800 transition-colors ${
                    feedbackSent === "helpful"
                      ? "text-emerald-400"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                  aria-label="Mark response as helpful"
                  type="button"
                >
                  <ThumbsUp className="h-3.5 w-3.5" />
                </button>
                <button
                  onClick={() => handleFeedback(false)}
                  disabled={feedbackLoading || feedbackSent !== null}
                  className={`p-1 rounded hover:bg-slate-800 transition-colors ${
                    feedbackSent === "unhelpful"
                      ? "text-rose-400"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                  aria-label="Mark response as unhelpful"
                  type="button"
                >
                  <ThumbsDown className="h-3.5 w-3.5" />
                </button>
                {feedbackSent && (
                  <span className="text-[10px] font-mono text-emerald-400 ml-1">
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
