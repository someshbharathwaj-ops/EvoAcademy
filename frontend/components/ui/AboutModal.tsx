"use client";

import React from "react";
import { X, Dna, BookOpen, ShieldCheck, Cpu, Database } from "lucide-react";

interface AboutModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const AboutModal: React.FC<AboutModalProps> = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs animate-in fade-in duration-150"
      role="dialog"
      aria-modal="true"
      aria-labelledby="about-modal-title"
    >
      <div
        className="w-full max-w-lg bg-white border border-slate-200 rounded-lg shadow-xl overflow-hidden flex flex-col max-h-[85vh]"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-200 bg-slate-50">
          <div className="flex items-center gap-2.5">
            <div className="h-7 w-7 rounded-md bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-700">
              <Dna className="h-4 w-4 stroke-[2.2]" />
            </div>
            <div>
              <h2 id="about-modal-title" className="text-sm font-semibold text-slate-900">
                About EvoAcademy
              </h2>
              <p className="text-[11px] text-slate-500">
                Evolutionary Computation AI Mentor
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1 rounded-md text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors"
            aria-label="Close dialog"
            type="button"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-5 overflow-y-auto space-y-4 text-xs text-slate-600 leading-relaxed">
          <div>
            <h3 className="font-semibold text-slate-900 mb-1 flex items-center gap-1.5 text-xs">
              <BookOpen className="h-3.5 w-3.5 text-blue-600 shrink-0" />
              Pedagogical Vision
            </h3>
            <p className="text-slate-600">
              EvoAcademy is an evidence-grounded AI mentor specializing in Genetic Algorithms, Evolution Strategies, Differential Evolution, Multi-Objective Optimization (NSGA-II), and Genetic Programming.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-900 mb-1 flex items-center gap-1.5 text-xs">
              <Database className="h-3.5 w-3.5 text-blue-600 shrink-0" />
              Verified Knowledge Base
            </h3>
            <p className="text-slate-600">
              All answers are grounded in an indexed corpus of 530 academic chunks comprising foundational textbook literature (A.E. Eiben & J.E. Smith, <em>Introduction to Evolutionary Computing</em>) and latest GECCO 2025 research publications.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-900 mb-1 flex items-center gap-1.5 text-xs">
              <Cpu className="h-3.5 w-3.5 text-blue-600 shrink-0" />
              Generation Model
            </h3>
            <p className="text-slate-600">
              Powered by a locally hosted <strong>Qwen3 8B</strong> language model via Ollama. Internal reasoning tokens are sanitized, prompts treat corpus documents as untrusted reference material to prevent prompt injection, and citations are strictly verified against actual indexed chunk IDs.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-900 mb-1 flex items-center gap-1.5 text-xs">
              <ShieldCheck className="h-3.5 w-3.5 text-blue-600 shrink-0" />
              Multi-Layer Guardrail Suite
            </h3>
            <p className="text-slate-600">
              Responses are verified by Factual, Pedagogical, and Code Guardrails. Unsupported questions transparently state corpus limitations rather than hallucinating citations.
            </p>
          </div>
        </div>

        <div className="p-3.5 border-t border-slate-200 bg-slate-50 flex justify-end">
          <button
            onClick={onClose}
            className="px-3.5 py-1.5 rounded-md bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs shadow-xs transition-colors"
            type="button"
          >
            Got it
          </button>
        </div>
      </div>
    </div>
  );
};
