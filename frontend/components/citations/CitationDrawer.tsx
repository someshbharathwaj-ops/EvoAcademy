"use client";

import React, { useState } from "react";
import { X, Book, FileText, Copy, Check } from "lucide-react";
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
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs animate-in fade-in duration-150"
      role="dialog"
      aria-modal="true"
      aria-labelledby="citation-drawer-title"
    >
      <div
        className="w-full max-w-lg bg-white border border-slate-200 rounded-lg shadow-xl overflow-hidden flex flex-col max-h-[90vh]"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Drawer Header */}
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-200 bg-slate-50">
          <div className="flex items-center gap-2.5">
            <div className="p-1.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
              {isTextbook ? (
                <Book className="h-4 w-4" />
              ) : (
                <FileText className="h-4 w-4" />
              )}
            </div>
            <div>
              <span className="text-[11px] font-mono uppercase tracking-wider text-blue-800 font-semibold">
                {isTextbook ? "Textbook Chapter" : "Academic Paper"}
              </span>
              <h2
                id="citation-drawer-title"
                className="text-sm font-semibold text-slate-900 line-clamp-1"
              >
                {citation.title || citation.source_id}
              </h2>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded text-slate-500 hover:text-slate-800 hover:bg-slate-200 transition-colors"
            aria-label="Close citation details"
            type="button"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Drawer Body */}
        <div className="p-5 overflow-y-auto space-y-4 text-xs leading-relaxed text-slate-700">
          {/* Metadata Grid */}
          <div className="grid grid-cols-2 gap-3 p-3 rounded-md bg-slate-50 border border-slate-200 font-mono text-[11px]">
            <div>
              <span className="text-slate-500 block mb-0.5">Source ID</span>
              <span className="text-slate-900 font-medium break-all">
                {citation.source_id}
              </span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Year / Venue</span>
              <span className="text-slate-900 font-medium">
                {citation.year ? `${citation.year}` : "N/A"}
                {citation.source_type && ` • ${citation.source_type}`}
              </span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Page Provenance</span>
              <span className="text-blue-800 font-medium">{pageInfo}</span>
            </div>

            <div>
              <span className="text-slate-500 block mb-0.5">Reference Type</span>
              <span className="text-slate-700">
                {isTextbook ? "Foundational Textbook" : "Peer-Reviewed Paper"}
              </span>
            </div>
          </div>

          {/* Section / Chapter */}
          {citation.section && (
            <div>
              <span className="text-slate-700 font-semibold block mb-1">
                Section & Topic Path:
              </span>
              <div className="p-2.5 rounded-md bg-slate-50 border border-slate-200 text-slate-800 font-sans">
                {citation.section}
              </div>
            </div>
          )}

          {/* Authors */}
          {citation.authors && citation.authors.length > 0 && (
            <div>
              <span className="text-slate-700 font-semibold block mb-1">
                Authors:
              </span>
              <p className="text-slate-800">
                {citation.authors.join(", ")}
              </p>
            </div>
          )}

          {/* Formatted Citation */}
          {citation.formatted_citation && (
            <div>
              <span className="text-slate-700 font-semibold block mb-1">
                Formatted Citation:
              </span>
              <div className="p-3 rounded-md bg-slate-50 border border-slate-200 font-mono text-[11px] text-slate-800 leading-normal">
                {citation.formatted_citation}
              </div>
            </div>
          )}

          {/* Relevant Extracted Text */}
          {citation.relevant_text && (
            <div>
              <span className="text-slate-700 font-semibold block mb-1">
                Retrieved Context Passage:
              </span>
              <div className="p-3 rounded-md bg-slate-50 border border-slate-200 text-slate-800 text-xs italic leading-relaxed font-serif">
                "{citation.relevant_text}"
              </div>
            </div>
          )}
        </div>

        {/* Drawer Footer Actions */}
        <div className="p-3.5 border-t border-slate-200 bg-slate-50 flex items-center justify-between">
          <button
            onClick={handleCopyCitation}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-white hover:bg-slate-100 border border-slate-300 text-xs font-medium text-slate-700 transition-colors"
            type="button"
          >
            {copied ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-600" />
                <span className="text-emerald-700">Copied</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5 text-slate-500" />
                <span>Copy Citation</span>
              </>
            )}
          </button>

          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-md bg-blue-700 hover:bg-blue-800 text-white text-xs font-medium transition-colors"
            type="button"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
