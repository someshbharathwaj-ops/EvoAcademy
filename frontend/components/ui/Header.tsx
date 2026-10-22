"use client";

import React from "react";
import { Dna, AlertTriangle, BookOpen, Layers, Menu } from "lucide-react";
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
    <header className="border-b border-slate-200 bg-white sticky top-0 z-30 px-4 lg:px-6 py-2.5 flex items-center justify-between">
      {/* Brand Identity */}
      <div className="flex items-center gap-3">
        {onToggleSidebar && (
          <button
            type="button"
            onClick={onToggleSidebar}
            aria-label="Toggle conversations drawer"
            className="lg:hidden p-1.5 rounded-md bg-white border border-slate-200 text-slate-600 hover:text-slate-900 hover:bg-slate-50"
          >
            <Menu className="h-4 w-4" />
          </button>
        )}
        <div className="h-8 w-8 rounded-md bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-800 shrink-0">
          <Dna className="h-4 w-4 stroke-[2]" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-sm sm:text-base font-semibold tracking-tight text-slate-900">
              EvoAcademy
            </h1>
            <span className="text-[10px] font-mono tracking-wider uppercase px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
              Research Mentor
            </span>
          </div>
          <p className="text-xs text-slate-500 hidden sm:block">
            Evolutionary Algorithms & Metaheuristic Optimization
          </p>
        </div>
      </div>

      {/* Controls & Telemetry */}
      <div className="flex items-center gap-2 sm:gap-3">
        {/* Backend Connectivity Status Pill */}
        <div
          className={`flex items-center gap-1.5 px-2 py-1 rounded-md text-xs font-mono transition-colors ${
            healthLoading
              ? "text-slate-500 bg-slate-50 border border-slate-200"
              : health && !healthError
              ? "text-slate-600 bg-slate-50 border border-slate-200"
              : "bg-rose-50 border border-rose-200 text-rose-700"
          }`}
          title={
            health && !healthError
              ? `Connected to ${health.service} (${health.version})`
              : healthError || "Checking connection..."
          }
        >
          {healthLoading ? (
            <span className="h-2 w-2 rounded-full bg-slate-400 animate-pulse" />
          ) : health && !healthError ? (
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              <span className="hidden md:inline text-[11px] text-slate-600">Live</span>
            </span>
          ) : (
            <span className="flex items-center gap-1">
              <AlertTriangle className="h-3 w-3 text-rose-500" />
              <span className="hidden md:inline text-[11px]">Offline</span>
            </span>
          )}
        </div>

        {/* Difficulty Depth Selector */}
        <div className="flex items-center gap-1.5 bg-white border border-slate-200 px-2 py-1 rounded-md">
          <Layers className="h-3.5 w-3.5 text-slate-500 hidden sm:block" />
          <select
            value={difficulty}
            onChange={(e) =>
              onDifficultyChange(
                e.target.value as "beginner" | "intermediate" | "advanced"
              )
            }
            className="bg-transparent text-xs text-slate-700 font-medium focus:outline-none cursor-pointer"
            aria-label="Pedagogical depth"
          >
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </div>

        {/* Documentation / About Trigger */}
        <button
          onClick={onOpenAbout}
          className="p-1.5 rounded-md bg-white border border-slate-200 hover:bg-slate-50 text-slate-600 hover:text-slate-900 transition-colors"
          title="About EvoAcademy knowledge base and policies"
          aria-label="About EvoAcademy"
        >
          <BookOpen className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
};
