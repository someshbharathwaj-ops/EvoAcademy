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
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-in fade-in duration-150"
      role="dialog"
      aria-modal="true"
      aria-labelledby="about-modal-title"
    >
      <div
        className="w-full max-w-lg bg-slate-900 border border-slate-700 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[85vh]"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800 bg-slate-950/50">
          <div className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-lg bg-gradient-to-tr from-cyan-600 to-sky-400 flex items-center justify-center text-slate-950 shadow">
              <Dna className="h-5 w-5 stroke-[2.2]" />
            </div>
            <div>
              <h2 id="about-modal-title" className="text-sm font-bold text-slate-100">
                About EvoAcademy
              </h2>
              <p className="text-[11px] text-slate-400">
                Evolutionary Computation AI Mentor
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            aria-label="Close dialog"
            type="button"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-5 overflow-y-auto space-y-4 text-xs text-slate-300 leading-relaxed">
          <div>
            <h3 className="font-semibold text-slate-100 mb-1 flex items-center gap-1.5">
              <BookOpen className="h-3.5 w-3.5 text-cyan-400" />
              Pedagogical Vision
            </h3>
            <p className="text-slate-400">
              EvoAcademy is an evidence-grounded AI mentor specializing in Genetic Algorithms, Evolution Strategies, Differential Evolution, Multi-Objective Optimization (NSGA-II), and Genetic Programming.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-100 mb-1 flex items-center gap-1.5">
              <Database className="h-3.5 w-3.5 text-cyan-400" />
              Verified Knowledge Base
            </h3>
            <p className="text-slate-400">
              All answers are grounded in an indexed corpus of 530 academic chunks comprising foundational textbook literature (A.E. Eiben & J.E. Smith, <em>Introduction to Evolutionary Computing</em>) and latest GECCO 2025 research publications.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-100 mb-1 flex items-center gap-1.5">
              <Cpu className="h-3.5 w-3.5 text-cyan-400" />
              Generation Model
            </h3>
            <p className="text-slate-400">
              Powered by a locally hosted <strong>Qwen3 8B</strong> language model via Ollama. Internal reasoning tokens are sanitized, prompts treat corpus documents as untrusted reference material to prevent prompt injection, and citations are strictly verified against actual indexed chunk IDs.
            </p>
          </div>

          <div>
            <h3 className="font-semibold text-slate-100 mb-1 flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-cyan-400" />
              Multi-Layer Guardrail Suite
            </h3>
            <p className="text-slate-400">
              Responses are verified by Factual, Pedagogical, and Code Guardrails. Unsupported questions transparently state corpus limitations rather than hallucinating citations.
            </p>
          </div>
        </div>

        <div className="p-4 border-t border-slate-800 bg-slate-950/40 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-semibold text-xs transition-colors"
            type="button"
          >
            Got it
          </button>
        </div>
      </div>
    </div>
  );
};
