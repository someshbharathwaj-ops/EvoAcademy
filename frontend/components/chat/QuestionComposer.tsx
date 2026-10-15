"use client";

import React, { useState, useRef, useEffect } from "react";
import { Send, Square, AlertCircle } from "lucide-react";

interface QuestionComposerProps {
  isLoading: boolean;
  onSubmit: (query: string) => void;
  onCancel?: () => void;
  initialQuery?: string;
  externalQuery?: string;
  onQueryChange?: (val: string) => void;
  placeholder?: string;
}

export const QuestionComposer: React.FC<QuestionComposerProps> = ({
  isLoading,
  onSubmit,
  onCancel,
  initialQuery = "",
  externalQuery,
  onQueryChange,
  placeholder = "Ask an Evolutionary Algorithms question (e.g., selection pressure, NSGA-II, crossover operators)...",
}) => {
  const [query, setQuery] = useState(initialQuery);
  const [errorHint, setErrorHint] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (initialQuery) {
      setQuery(initialQuery);
      if (textareaRef.current) {
        textareaRef.current.focus();
      }
    }
  }, [initialQuery]);

  useEffect(() => {
    if (externalQuery !== undefined && externalQuery !== null) {
      setQuery(externalQuery);
      if (externalQuery && textareaRef.current) {
        textareaRef.current.focus();
        textareaRef.current.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    }
  }, [externalQuery]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(
        textareaRef.current.scrollHeight,
        180
      )}px`;
    }
  }, [query]);

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      setErrorHint("Please enter a question about Evolutionary Algorithms.");
      return;
    }
    setErrorHint(null);
    onSubmit(trimmed);
    setQuery("");
    onQueryChange?.("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full bg-slate-950/80 border-t border-slate-800 p-3 sm:p-4 sticky bottom-0 z-20 backdrop-blur-md">
      <div className="max-w-4xl mx-auto">
        <form onSubmit={handleSubmit} className="relative">
          <div className="flex flex-col bg-slate-900 border border-slate-700/80 focus-within:border-slate-500 rounded-2xl shadow-lg transition-all">
            <textarea
              ref={textareaRef}
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                onQueryChange?.(e.target.value);
                if (errorHint) setErrorHint(null);
              }}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
              rows={1}
              placeholder={placeholder}
              className="w-full bg-transparent px-4 py-3.5 text-sm text-slate-100 placeholder-slate-500 resize-none focus:outline-none disabled:opacity-50 tracking-[-0.01em]"
              aria-label="Ask an Evolutionary Algorithms question"
            />

            <div className="flex items-center justify-between px-3 py-2 border-t border-slate-800/80 bg-slate-950/40 rounded-b-2xl">
              <span className="text-[11px] text-slate-500 hidden sm:inline tracking-[-0.01em]">
                Press <kbd className="px-1 py-0.5 rounded bg-slate-800 text-slate-400 font-mono text-[10px]">Enter</kbd> to inquire, <kbd className="px-1 py-0.5 rounded bg-slate-800 text-slate-400 font-mono text-[10px]">Shift+Enter</kbd> for newline
              </span>
              <span className="text-[11px] text-slate-500 sm:hidden">
                {query.length} chars
              </span>

              <div className="flex items-center gap-2">
                {isLoading && onCancel ? (
                  <button
                    type="button"
                    onClick={onCancel}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition-colors"
                    aria-label="Cancel active request"
                  >
                    <Square className="h-3.5 w-3.5 text-amber-400" />
                    <span>Stop</span>
                  </button>
                ) : (
                  <button
                    type="submit"
                    disabled={isLoading || !query.trim()}
                    className="flex items-center gap-1.5 px-4 py-1.5 rounded-xl bg-slate-100 hover:bg-white disabled:bg-slate-800 disabled:text-slate-600 text-slate-950 font-medium text-xs transition-all shadow-sm disabled:shadow-none"
                    aria-label="Send query to EvoAcademy mentor"
                  >
                    <span>Inquire</span>
                    <Send className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>
            </div>
          </div>

          {errorHint && (
            <div className="flex items-center gap-1.5 mt-2 text-xs text-rose-400 animate-in fade-in">
              <AlertCircle className="h-3.5 w-3.5" />
              <span>{errorHint}</span>
            </div>
          )}
        </form>
      </div>
    </div>
  );
};
