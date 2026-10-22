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
        <div className="flex items-start gap-2.5 my-3 animate-in fade-in duration-150">
          <div className="h-7 w-7 rounded-md bg-white border border-slate-300 flex items-center justify-center text-slate-700 shrink-0 mt-1 shadow-xs">
            <Loader2 className="h-3.5 w-3.5 animate-spin text-slate-600" />
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-3.5 text-xs text-slate-700 shadow-xs max-w-md">
            <div className="flex items-center gap-2 mb-1.5">
              <span className="font-semibold text-slate-900">Synthesizing Literature Response</span>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
                Ollama • Qwen3 8B
              </span>
            </div>
            <p className="text-slate-500 leading-relaxed text-[11px]">
              Searching literature corpus (ChromaDB + BM25), assessing evidence sufficiency, and generating grounded response...
            </p>
            <div className="mt-2.5 flex items-center gap-1.5">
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
