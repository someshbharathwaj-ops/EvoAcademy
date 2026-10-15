"use client";

import React, { useEffect, useRef } from "react";
import { ChatMessage, CitationResponse } from "@/types/mentor";
import { MessageItem } from "./MessageItem";
import { Loader2 } from "lucide-react";

interface MessageListProps {
  messages: ChatMessage[];
  isLoading: boolean;
  onOpenCitation: (citation: CitationResponse) => void;
  onRetry: (messageId: string) => void;
  onSelectInquiry?: (inquiry: string) => void;
  onSelectActionStep?: (question: string) => void;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isLoading,
  onOpenCitation,
  onRetry,
  onSelectInquiry,
  onSelectActionStep,
}) => {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView?.({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="flex-1 overflow-y-auto px-4 lg:px-8 py-4 space-y-4">
      {messages.map((msg) => (
        <MessageItem
          key={msg.id}
          message={msg}
          onOpenCitation={onOpenCitation}
          onRetry={() => onRetry(msg.id)}
          onSelectInquiry={onSelectInquiry}
          onSelectActionStep={onSelectActionStep}
        />
      ))}

      {/* Real-time inference loading state */}
      {isLoading && (
        <div className="flex items-start gap-3 my-4 animate-in fade-in duration-200">
          <div className="h-8 w-8 rounded-lg bg-slate-900 border border-slate-700 flex items-center justify-center text-slate-300 shrink-0 mt-1 shadow-sm">
            <Loader2 className="h-4 w-4 animate-spin text-slate-300" />
          </div>

          <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 text-xs text-slate-300 shadow-sm max-w-md">
            <div className="flex items-center gap-2 mb-2">
              <span className="font-medium text-slate-200 tracking-[-0.01em]">Synthesizing Literature Response</span>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                Ollama • Qwen3 8B
              </span>
            </div>
            <p className="text-slate-400 leading-relaxed text-[11px] tracking-[-0.01em]">
              Searching literature corpus (ChromaDB + BM25), assessing evidence sufficiency, and generating grounded response...
            </p>
            <div className="mt-3 flex items-center gap-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.3s]" />
              <span className="h-1.5 w-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.15s]" />
              <span className="h-1.5 w-1.5 rounded-full bg-slate-400 animate-bounce" />
            </div>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
};
