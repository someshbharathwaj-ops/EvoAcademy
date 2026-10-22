"use client";

import React from "react";
import { Compass, ArrowRight } from "lucide-react";
import { IntentType } from "@/types/mentor";

interface ExamplePrompt {
  id: string;
  category: string;
  intent: IntentType;
  prompt: string;
  hint: string;
}

const EXAMPLES: ExamplePrompt[] = [
  {
    id: "ex-1",
    category: "Foundations",
    intent: "WHAT_IS",
    prompt: "What is the distinction between genotype and phenotype in Evolutionary Algorithms?",
    hint: "Definitions, chromosome representations & mappings",
  },
  {
    id: "ex-2",
    category: "Suitability",
    intent: "CAN_I_USE",
    prompt: "When should I use an evolution strategy instead of a genetic algorithm for continuous optimization?",
    hint: "Continuous vs. discrete domains, self-adaptation",
  },
  {
    id: "ex-3",
    category: "Procedure",
    intent: "HOW_TO",
    prompt: "Walk me through the non-dominated sorting procedure in NSGA-II step by step.",
    hint: "Pareto dominance, crowding distance, elitism",
  },
  {
    id: "ex-4",
    category: "Dynamics",
    intent: "WHAT_IS",
    prompt: "Help me understand the exploration versus exploitation trade-off in evolutionary computation.",
    hint: "Selection pressure, diversity, premature convergence",
  },
  {
    id: "ex-5",
    category: "Debugging",
    intent: "CODE_HELP",
    prompt: "My genetic algorithm rapidly converges to identical fitness scores within 5 generations. What operator or parameter issues should I check?",
    hint: "Mutation rate, selection pressure, diversity loss",
  },
];

interface ExamplePromptsProps {
  onSelectPrompt: (prompt: string) => void;
}

export const ExamplePrompts: React.FC<ExamplePromptsProps> = ({
  onSelectPrompt,
}) => {
  return (
    <div className="w-full my-3">
      <div className="flex items-center gap-1.5 mb-2.5 text-xs font-semibold uppercase tracking-wider text-slate-700">
        <Compass className="h-3.5 w-3.5 text-slate-500" />
        <span>Curated Inquiry Starters</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5">
        {EXAMPLES.map((ex) => (
          <button
            key={ex.id}
            onClick={() => onSelectPrompt(ex.prompt)}
            className="group flex flex-col justify-between text-left p-3 rounded-md border border-slate-200 bg-white hover:bg-slate-50 hover:border-slate-300 transition-colors shadow-xs"
            type="button"
          >
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <span className="text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200 font-medium">
                  {ex.category}
                </span>
                <span className="text-[10px] text-slate-400 font-mono">
                  {ex.intent}
                </span>
              </div>
              <p className="text-xs font-medium text-slate-900 group-hover:text-blue-700 transition-colors leading-snug">
                "{ex.prompt}"
              </p>
            </div>

            <div className="flex items-center justify-between mt-2 pt-1.5 border-t border-slate-100">
              <span className="text-[11px] text-slate-500 line-clamp-1">
                {ex.hint}
              </span>
              <ArrowRight className="h-3 w-3 text-slate-400 group-hover:text-blue-600 group-hover:translate-x-0.5 transition-all shrink-0 ml-1.5" />
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};
