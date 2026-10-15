"use client";

import React from "react";
import { Dna, CheckCircle2, AlertTriangle, BookOpen, Layers, Menu } from "lucide-react";
import { HealthResponse } from "@/types/mentor";

interface HeaderProps {
  health: HealthResponse | null;
  healthLoading: boolean;
  healthError: string | null;
  difficulty: "beginner" | "intermediate" | "advanced";
  onDifficultyChange: (level: "beginner" | "intermediate" | "advanced") => void;
  onOpenAbout: () => void;
  onToggleSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  health,
  healthLoading,
  healthError,
  difficulty,
  onDifficultyChange,
  onOpenAbout,
  onToggleSidebar,
}) => {
  return (
    <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-30 px-4 lg:px-8 py-3.5 flex items-center justify-between">
      {/* Brand Identity */}
      <div className="flex items-center gap-3">
        {onToggleSidebar && (
          <button
            type="button"
            onClick={onToggleSidebar}
            aria-label="Toggle conversations drawer"
            className="lg:hidden p-1.5 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:text-white"
          >
            <Menu className="h-4 w-4" />
          </button>
        )}
        <div className="h-9 w-9 rounded-lg bg-slate-900 border border-slate-700 flex items-center justify-center text-slate-200 shadow-sm">
          <Dna className="h-5 w-5 stroke-[2]" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-base font-semibold tracking-[-0.02em] text-slate-100">
              EvoAcademy
            </h1>
            <span className="text-[10px] font-mono tracking-wider uppercase px-1.5 py-0.5 rounded bg-slate-900 text-slate-300 border border-slate-700/80">
              Research Mentor
            </span>
          </div>
          <p className="text-xs text-slate-400 hidden sm:block tracking-[-0.01em]">
            Evolutionary Algorithms & Metaheuristic Optimization
          </p>
        </div>
      </div>

      {/* Controls & Telemetry */}
      <div className="flex items-center gap-3 sm:gap-4">
        {/* Backend Connectivity Status Pill */}
        <div
          className={`flex items-center gap-1.5 px-2 py-0.5 rounded-full text-xs transition-colors ${
            healthLoading
              ? "text-slate-400"
              : health && !healthError
              ? "text-emerald-400"
              : "bg-rose-950/40 border border-rose-800/50 text-rose-300"
          }`}
          title={
            health && !healthError
              ? `Connected to ${health.service} (${health.version})`
              : healthError || "Checking connection..."
          }
        >
          {healthLoading ? (
            <span className="h-2 w-2 rounded-full bg-slate-500 animate-pulse" />
          ) : health && !healthError ? (
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              <span className="hidden md:inline text-[11px] text-slate-400">Live</span>
            </span>
          ) : (
            <span className="flex items-center gap-1">
              <AlertTriangle className="h-3 w-3 text-rose-400" />
              <span className="hidden md:inline text-[11px]">Offline</span>
            </span>
          )}
        </div>

        {/* Difficulty Depth Selector */}
        <div className="flex items-center gap-1 bg-slate-900 border border-slate-800 px-2 py-1 rounded-lg">
          <Layers className="h-3.5 w-3.5 text-slate-400 hidden sm:block" />
          <select
            value={difficulty}
            onChange={(e) =>
              onDifficultyChange(
                e.target.value as "beginner" | "intermediate" | "advanced"
              )
            }
            className="bg-transparent text-xs text-slate-200 font-medium focus:outline-none cursor-pointer"
            aria-label="Pedagogical depth"
          >
            <option value="beginner" className="bg-slate-900 text-slate-200">
              Beginner
            </option>
            <option value="intermediate" className="bg-slate-900 text-slate-200">
              Intermediate
            </option>
            <option value="advanced" className="bg-slate-900 text-slate-200">
              Advanced
            </option>
          </select>
        </div>

        {/* Documentation / About Trigger */}
        <button
          onClick={onOpenAbout}
          className="p-2 rounded-lg bg-slate-900 border border-slate-800 hover:border-slate-700 text-slate-300 hover:text-white transition-colors"
          title="About EvoAcademy knowledge base and policies"
          aria-label="About EvoAcademy"
        >
          <BookOpen className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
};
