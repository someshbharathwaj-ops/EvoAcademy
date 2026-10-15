"use client";

import React from "react";
import { HelpCircle, Scale, Compass, Code, Info } from "lucide-react";
import { IntentType } from "@/types/mentor";

interface TeachingModeSelectorProps {
  lastDetectedIntent?: IntentType | null;
  selectedTemplateIntent?: IntentType | null;
  onSelectTemplateIntent?: (intent: IntentType) => void;
}

interface ModeMetadata {
  id: IntentType;
  title: string;
  badge: string;
  description: string;
  icon: React.ElementType;
  exampleQueryPrefix: string;
}

const MODES: ModeMetadata[] = [
  {
    id: "WHAT_IS",
    title: "What Is",
    badge: "Concepts",
    description: "Rigorous definitions, mathematical foundations, and intuitive conceptual analogies.",
    icon: HelpCircle,
    exampleQueryPrefix: "What is ",
  },
  {
    id: "CAN_I_USE",
    title: "Can I Use",
    badge: "Suitability",
    description: "Evaluates algorithm fitness against your search space, constraints, and objective count.",
    icon: Scale,
    exampleQueryPrefix: "Can I use ",
  },
  {
    id: "HOW_TO",
    title: "How To",
    badge: "Procedures",
    description: "Prerequisites, algorithmic workflows, operator design choices, and common pitfalls.",
    icon: Compass,
    exampleQueryPrefix: "How do I configure ",
  },
  {
    id: "CODE_HELP",
    title: "Code Help",
    badge: "Debugging",
    description: "Progressive pedagogical hints for operator bugs, selection logic, and fitness functions.",
    icon: Code,
    exampleQueryPrefix: "Help me debug this ",
  },
];

export const TeachingModeSelector: React.FC<TeachingModeSelectorProps> = ({
  lastDetectedIntent,
  selectedTemplateIntent,
  onSelectTemplateIntent,
}) => {
  return (
    <div className="w-full bg-slate-900/60 border border-slate-800 rounded-xl p-3 sm:p-4 my-2">
      <div className="flex items-center justify-between mb-2.5">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 uppercase tracking-wider">
          <Info className="h-3.5 w-3.5 text-slate-400" />
          <span>Pedagogical Teaching Modes</span>
        </div>
        {lastDetectedIntent && (
          <div className="flex items-center gap-1.5 text-xs text-slate-400">
            <span>Last Detected Mode:</span>
            <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-200 border border-slate-700">
              {lastDetectedIntent}
            </span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
        {MODES.map((mode) => {
          const Icon = mode.icon;
          const isDetected = lastDetectedIntent === mode.id;
          const isSelected = selectedTemplateIntent === mode.id;

          return (
            <button
              key={mode.id}
              onClick={() => onSelectTemplateIntent && onSelectTemplateIntent(mode.id)}
              className={`flex flex-col text-left p-3 rounded-lg border transition-all duration-150 relative ${
                isDetected
                  ? "bg-slate-850 border-slate-600 shadow-sm"
                  : isSelected
                  ? "bg-slate-800/80 border-slate-600"
                  : "bg-slate-950/40 border-slate-800/80 hover:border-slate-700 hover:bg-slate-900/50"
              }`}
              type="button"
            >
              <div className="flex items-center justify-between w-full mb-1">
                <div className="flex items-center gap-2">
                  <div
                    className={`p-1.5 rounded-md ${
                      isDetected
                        ? "bg-slate-700 text-white"
                        : "bg-slate-800 text-slate-300"
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                  </div>
                  <span className="text-xs font-semibold text-slate-200">
                    {mode.title}
                  </span>
                </div>
                <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                  {mode.badge}
                </span>
              </div>
              <p className="text-[11px] text-slate-400 leading-snug line-clamp-2 mt-0.5">
                {mode.description}
              </p>
            </button>
          );
        })}
      </div>
    </div>
  );
};
