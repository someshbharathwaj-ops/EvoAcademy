"use client";

import React, { useState } from "react";
import { X, Book, FileText, Copy, Check, ExternalLink, Bookmark } from "lucide-react";
import { CitationResponse } from "@/types/mentor";
import { formatPageProvenance } from "@/lib/utils";

interface CitationDrawerProps {
  citation: CitationResponse | null;
  isOpen: boolean;
  onClose: () => void;
}

export const CitationDrawer: React.FC<CitationDrawerProps> = ({
  citation,
  isOpen,
  onClose,
}) => {
  const [copied, setCopied] = useState(false);

  if (!isOpen || !citation) return null;

  const isTextbook =
    citation.source_type?.toLowerCase() === "textbook" ||
    citation.source_id.includes("eiben_smith");

  const pageInfo = formatPageProvenance(citation);

  const handleCopyCitation = async () => {
    const textToCopy =
      citation.formatted_citation ||
      `${citation.title || "Evolutionary Computation Source"} (${citation.year || "n.d."}). Source ID: ${citation.source_id}`;

    try {
      await navigator.clipboard.writeText(textToCopy);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm animate-in fade-in duration-200"
      role="dialog"
      aria-modal="true"
      aria-labelledby="citation-drawer-title"
    >
      <div
        className="w-full max-w-lg bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Drawer Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800 bg-slate-950/60">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-cyan-950 text-cyan-400 border border-cyan-800/60">
              {isTextbook ? (
                <Book className="h-4 w-4" />
              ) : (
                <FileText className="h-4 w-4" />
              )}
            </div>
            <div>
              <span className="text-[11px] font-mono uppercase tracking-wider text-cyan-400 font-semibold">
                {isTextbook ? "Textbook Chapter" : "Academic Paper"}
              </span>
              <h2
                id="citation-drawer-title"
                className="text-sm font-semibold text-slate-100 line-clamp-1"
              >
                {citation.title || citation.source_id}
              </h2>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            aria-label="Close citation details"
            type="button"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Drawer Body */}
        <div className="p-5 overflow-y-auto space-y-4 text-xs leading-relaxed text-slate-300">
          {/* Metadata Grid */}
          <div className="grid grid-cols-2 gap-3 p-3 rounded-xl bg-slate-950/50 border border-slate-800 font-mono text-[11px]">
            <div>
              <span className="text-slate-500 block mb-0.5">Source ID</span>
              <span className="text-slate-200 font-medium break-all">
                {citation.source_id}
              </span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Year / Venue</span>
              <span className="text-slate-200 font-medium">
                {citation.year ? `${citation.year}` : "N/A"}
                {citation.source_type && ` • ${citation.source_type}`}
              </span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Page Provenance</span>
              <span className="text-cyan-300 font-medium">{pageInfo}</span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Reference Type</span>
              <span className="text-slate-300">
                {isTextbook ? "Foundational Textbook" : "Peer-Reviewed Paper"}
              </span>
            </div>
          </div>

          {/* Section / Chapter */}
          {citation.section && (
            <div>
              <span className="text-slate-400 font-semibold block mb-1">
                Section & Topic Path:
              </span>
              <div className="p-2.5 rounded-lg bg-slate-950/40 border border-slate-800 text-slate-200 font-sans">
                {citation.section}
              </div>
            </div>
          )}

          {/* Authors */}
          {citation.authors && citation.authors.length > 0 && (
            <div>
              <span className="text-slate-400 font-semibold block mb-1">
                Authors:
              </span>
              <p className="text-slate-300">
                {citation.authors.join(", ")}
              </p>
            </div>
          )}

          {/* Relevant Excerpt */}
          {citation.relevant_text && (
            <div>
              <span className="text-slate-400 font-semibold block mb-1">
                Verified Literature Excerpt:
              </span>
              <div className="p-3 rounded-lg bg-slate-950/80 border border-slate-800 text-slate-300 italic text-[11px] leading-relaxed font-sans">
                "{citation.relevant_text}"
              </div>
            </div>
          )}

          {/* Academic Formatted Citation */}
          <div>
            <div className="flex items-center justify-between mb-1">
              <span className="text-slate-400 font-semibold">
                Formatted Citation (IEEE / ACM):
              </span>
              <button
                onClick={handleCopyCitation}
                className="flex items-center gap-1 text-[11px] font-medium text-cyan-400 hover:text-cyan-300 transition-colors"
                type="button"
              >
                {copied ? (
                  <>
                    <Check className="h-3 w-3 text-emerald-400" />
                    <span className="text-emerald-300">Copied</span>
                  </>
                ) : (
                  <>
                    <Copy className="h-3 w-3" />
                    <span>Copy Citation</span>
                  </>
                )}
              </button>
            </div>
            <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 font-mono text-[11px] text-slate-200 break-words">
              {citation.formatted_citation ||
                `${citation.title || "Evolutionary Algorithm Corpus"}. Retrieved from EvoAcademy verified knowledge base.`}
            </div>
          </div>
        </div>

        {/* Drawer Footer */}
        <div className="flex items-center justify-between px-5 py-3 border-t border-slate-800 bg-slate-950/40 text-xs">
          <span className="text-[11px] text-slate-500 flex items-center gap-1">
            <Bookmark className="h-3 w-3 text-cyan-500" />
            Verified against indexed ChromaDB / BM25 assets
          </span>
          <button
            onClick={onClose}
            className="px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition-colors"
            type="button"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
