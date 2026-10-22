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
    description: "Definitions, mathematical foundations, and intuitive conceptual analogies.",
    icon: HelpCircle,
    exampleQueryPrefix: "What is ",
  },
  {
    id: "CAN_I_USE",
    title: "Can I Use",
    badge: "Suitability",
    description: "Evaluates algorithm fitness against search space, constraints, and objectives.",
    icon: Scale,
    exampleQueryPrefix: "Can I use ",
  },
  {
    id: "HOW_TO",
    title: "How To",
    badge: "Procedures",
    description: "Prerequisites, algorithmic workflows, operator choices, and common pitfalls.",
    icon: Compass,
    exampleQueryPrefix: "How do I configure ",
  },
  {
    id: "CODE_HELP",
    title: "Code Help",
    badge: "Debugging",
    description: "Progressive pedagogical hints for operator bugs, selection logic, and fitness.",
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
    <div className="w-full bg-white border border-slate-200 rounded-lg p-3 my-2.5">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700 uppercase tracking-wider">
          <Info className="h-3.5 w-3.5 text-slate-500" />
          <span>Pedagogical Teaching Modes</span>
        </div>
        {lastDetectedIntent && (
          <div className="flex items-center gap-1.5 text-xs text-slate-500">
            <span>Last Detected Mode:</span>
            <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-slate-100 text-slate-800 border border-slate-200">
              {lastDetectedIntent}
            </span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
        {MODES.map((mode) => {
          const Icon = mode.icon;
          const isDetected = lastDetectedIntent === mode.id;
          const isSelected = selectedTemplateIntent === mode.id;

          return (
            <button
              key={mode.id}
              onClick={() => onSelectTemplateIntent && onSelectTemplateIntent(mode.id)}
              className={`flex flex-col text-left p-2.5 rounded-md border transition-colors duration-150 relative ${
                isDetected
                  ? "bg-blue-50/50 border-blue-400 ring-1 ring-blue-400"
                  : isSelected
                  ? "bg-blue-50/30 border-blue-300"
                  : "bg-slate-50/50 border-slate-200 hover:border-slate-300 hover:bg-slate-100/60"
              }`}
              type="button"
            >
              <div className="flex items-center justify-between w-full mb-1">
                <div className="flex items-center gap-1.5">
                  <div
                    className={`p-1 rounded ${
                      isDetected
                        ? "bg-blue-600 text-white"
                        : "bg-white border border-slate-200 text-slate-700"
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                  </div>
                  <span className="text-xs font-semibold text-slate-900">
                    {mode.title}
                  </span>
                </div>
                <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
                  {mode.badge}
                </span>
              </div>
              <p className="text-[11px] text-slate-500 leading-snug line-clamp-2 mt-0.5">
                {mode.description}
              </p>
            </button>
          );
        })}
      </div>
    </div>
  );
};
