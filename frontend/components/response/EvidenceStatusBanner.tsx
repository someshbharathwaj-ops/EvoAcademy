"use client";

import React from "react";
import { ShieldCheck, AlertCircle, AlertTriangle } from "lucide-react";
import { EvidenceSufficiency } from "@/types/mentor";

interface EvidenceStatusBannerProps {
  status: EvidenceSufficiency;
  citationCount: number;
}

export const EvidenceStatusBanner: React.FC<EvidenceStatusBannerProps> = ({
  status,
  citationCount,
}) => {
  if (status === "strong") {
    return (
      <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-950/40 border border-emerald-800/60 text-emerald-300 text-xs">
        <ShieldCheck className="h-4 w-4 text-emerald-400 shrink-0" />
        <span className="font-medium">
          Grounded in Evolutionary Computation Literature ({citationCount} verified {citationCount === 1 ? "source" : "sources"})
        </span>
      </div>
    );
  }

  if (status === "partial") {
    return (
      <div className="flex items-start gap-2 px-3 py-2 rounded-lg bg-amber-950/40 border border-amber-800/60 text-amber-200 text-xs">
        <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold block text-amber-100">
            Partial Literature Support
          </span>
          <span className="text-amber-300/90 text-[11px] leading-tight">
            The knowledge base partially supports this topic. Core concepts are referenced, but specific parameter guidelines or empirical benchmarks require additional qualification.
          </span>
        </div>
      </div>
    );
  }

  // status === "none"
  return (
    <div className="flex items-start gap-2 px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-slate-300 text-xs">
      <AlertCircle className="h-4 w-4 text-slate-400 shrink-0 mt-0.5" />
      <div>
        <span className="font-semibold block text-slate-200">
          Insufficient Corpus Grounding
        </span>
        <span className="text-slate-400 text-[11px] leading-tight">
          The curated Evolutionary Algorithms corpus lacks direct evidence for this specific query. Rather than fabricating citations, the mentor provides foundational domain principles.
        </span>
      </div>
    </div>
  );
};
