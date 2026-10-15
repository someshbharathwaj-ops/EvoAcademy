"use client";

import React, { useState, useRef, useEffect } from "react";
import { AlertTriangle, X, Info } from "lucide-react";

interface WarningDetailsPopoverProps {
  warnings: string[];
}

export function WarningDetailsPopover({ warnings }: WarningDetailsPopoverProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [isPinned, setIsPinned] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  if (!warnings || warnings.length === 0) {
    return null;
  }

  // Dismiss on Escape key
  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
        setIsPinned(false);
      }
    }

    if (isOpen) {
      window.addEventListener("keydown", handleKeyDown);
    }
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  // Dismiss on click outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (
        containerRef.current &&
        !containerRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false);
        setIsPinned(false);
      }
    }

    if (isOpen) {
      document.addEventListener("mousedown", handleClickOutside);
    }
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [isOpen]);

  const handleMouseEnter = () => {
    if (!isPinned) {
      setIsOpen(true);
    }
  };

  const handleMouseLeave = () => {
    if (!isPinned) {
      setIsOpen(false);
    }
  };

  const handleToggle = () => {
    if (isOpen && isPinned) {
      setIsOpen(false);
      setIsPinned(false);
    } else {
      setIsOpen(true);
      setIsPinned(true);
    }
  };

  return (
    <div
      ref={containerRef}
      className="relative inline-block"
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      <button
        type="button"
        onClick={handleToggle}
        aria-expanded={isOpen}
        aria-haspopup="dialog"
        aria-label={`Evidence and caution notes: ${warnings.length} available. Click or hover to inspect.`}
        className={`flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-mono font-medium transition-all focus:outline-none focus:ring-2 focus:ring-amber-500/60 ${
          isOpen
            ? "bg-amber-900/60 text-amber-200 border border-amber-600 shadow-sm shadow-amber-950"
            : "bg-amber-950/40 text-amber-300 hover:bg-amber-900/40 border border-amber-800/50"
        }`}
      >
        <AlertTriangle className="h-3 w-3 text-amber-400 shrink-0" />
        <span>{warnings.length} {warnings.length === 1 ? "Caution Note" : "Caution Notes"}</span>
      </button>

      {isOpen && (
        <div
          role="dialog"
          aria-label="Cautionary and evidence details"
          className="absolute z-30 left-0 sm:left-auto sm:right-0 mt-1.5 w-[310px] sm:w-[380px] p-3 rounded-xl bg-slate-900 border border-amber-800/70 shadow-xl shadow-black/80 text-xs text-slate-200 animate-in fade-in zoom-in-95 duration-150"
        >
          <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-800">
            <div className="flex items-center gap-1.5 font-semibold text-amber-300">
              <Info className="h-3.5 w-3.5 text-amber-400" />
              <span>Evidence & Caution Notes ({warnings.length})</span>
            </div>
            <button
              type="button"
              onClick={() => {
                setIsOpen(false);
                setIsPinned(false);
              }}
              aria-label="Dismiss caution notes"
              className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 transition-colors"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>

          <div className="max-h-[260px] overflow-y-auto space-y-2 pr-1 divide-y divide-slate-800/60">
            {warnings.map((warn, idx) => (
              <div key={idx} className="pt-2 first:pt-0 flex items-start gap-2">
                <AlertTriangle className="h-3.5 w-3.5 text-amber-400 shrink-0 mt-0.5" />
                <p className="text-[11px] leading-relaxed text-amber-200/90 break-words">
                  {warn}
                </p>
              </div>
            ))}
          </div>

          <div className="mt-2.5 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[10px] text-slate-400">
            <span>Nonfatal evidence caveat</span>
            <span className="font-mono text-slate-500">Esc to close</span>
          </div>
        </div>
      )}
    </div>
  );
}
