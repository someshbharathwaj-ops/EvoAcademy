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
      <div className="flex items-center gap-2 px-3 py-1.5 rounded-md bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs">
        <ShieldCheck className="h-4 w-4 text-emerald-600 shrink-0" />
        <span className="font-medium">
          Grounded in Evolutionary Computation Literature ({citationCount} verified {citationCount === 1 ? "source" : "sources"})
        </span>
      </div>
    );
  }

  if (status === "partial") {
    return (
      <div className="flex items-start gap-2 px-3 py-2 rounded-md bg-amber-50 border border-amber-200 text-amber-900 text-xs">
        <AlertTriangle className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold block text-amber-900">
            Partial Literature Support
          </span>
          <span className="text-amber-800 text-[11px] leading-tight">
            The knowledge base partially supports this topic. Core concepts are referenced, but specific parameter guidelines or empirical benchmarks require additional qualification.
          </span>
        </div>
      </div>
    );
  }

  // status === "none"
  return (
    <div className="flex items-start gap-2 px-3 py-2 rounded-md bg-slate-50 border border-slate-200 text-slate-800 text-xs">
      <AlertCircle className="h-4 w-4 text-slate-500 shrink-0 mt-0.5" />
      <div>
        <span className="font-semibold block text-slate-900">
          Insufficient Corpus Grounding
        </span>
        <span className="text-slate-600 text-[11px] leading-tight">
          The curated Evolutionary Algorithms corpus lacks direct evidence for this specific query. Rather than fabricating citations, the mentor provides foundational domain principles.
        </span>
      </div>
    </div>
  );
};
