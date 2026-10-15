"use client";

import React, { useState } from "react";
import {
  MessageSquare,
  Plus,
  Trash2,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  Layers,
  X,
  AlertCircle,
} from "lucide-react";
import { Conversation } from "@/types/mentor";

export function generateDeterministicTitle(firstQuery: string): string {
  if (!firstQuery || !firstQuery.trim()) return "New Dialogue";
  let clean = firstQuery.trim();
  // Strip compound or single leading question prefixes
  clean = clean.replace(
    /^(can you\s+|could you\s+|please\s+)?(explain|tell me about|what is|what are|how to|how do i|how does)\s+/i,
    ""
  );
  clean = clean.replace(/^(can you|could you|please)\s+/i, "");
  clean = clean.replace(/[?!.]+$/, "").trim();
  if (!clean) clean = firstQuery.trim().replace(/[?!.]+$/, "");
  clean = clean.charAt(0).toUpperCase() + clean.slice(1);
  if (clean.length > 40) {
    const truncated = clean.substring(0, 40);
    const lastSpace = truncated.lastIndexOf(" ");
    return (lastSpace > 16 ? truncated.substring(0, lastSpace) : truncated) + "...";
  }
  return clean;
}

interface ConversationSidebarProps {
  conversations: Conversation[];
  activeConversationId: string;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
  isOpen: boolean;
  onCloseMobile: () => void;
  isDesktopCollapsed: boolean;
  onToggleDesktopCollapse: () => void;
}

export function ConversationSidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  onDeleteConversation,
  isOpen,
  onCloseMobile,
  isDesktopCollapsed,
  onToggleDesktopCollapse,
}: ConversationSidebarProps) {
  const [deleteConfirmId, setDeleteConfirmId] = useState<string | null>(null);

  const handleDeleteClick = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setDeleteConfirmId(id);
  };

  const handleConfirmDelete = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    onDeleteConversation(id);
    setDeleteConfirmId(null);
  };

  const handleCancelDelete = (e: React.MouseEvent) => {
    e.stopPropagation();
    setDeleteConfirmId(null);
  };

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden animate-in fade-in duration-200"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      )}

      {/* Sidebar Container */}
      <aside
        aria-label="Conversation dialogue history"
        className={`fixed lg:static top-0 bottom-0 left-0 z-50 flex flex-col bg-slate-950 border-r border-slate-800 transition-all duration-300 ease-in-out ${
          isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        } ${
          isDesktopCollapsed
            ? "lg:w-16 w-72"
            : "w-72"
        }`}
      >
        {/* Sidebar Header */}
        <div className="flex items-center justify-between p-3.5 border-b border-slate-800/80">
          {!isDesktopCollapsed ? (
            <div className="flex items-center gap-2 overflow-hidden">
              <div className="h-7 w-7 rounded-lg bg-gradient-to-br from-cyan-500 to-indigo-600 flex items-center justify-center text-white shrink-0 shadow-sm">
                <Layers className="h-4 w-4" />
              </div>
              <div className="truncate">
                <span className="font-semibold text-xs tracking-tight text-slate-200">
                  Dialogues
                </span>
                <span className="ml-1.5 text-[10px] font-mono text-slate-400">
                  ({conversations.length})
                </span>
              </div>
            </div>
          ) : (
            <div className="mx-auto">
              <div className="h-7 w-7 rounded-lg bg-gradient-to-br from-cyan-500 to-indigo-600 flex items-center justify-center text-white shadow-sm">
                <Layers className="h-4 w-4" />
              </div>
            </div>
          )}

          <div className="flex items-center gap-1">
            {/* Desktop Collapse Toggle */}
            <button
              type="button"
              onClick={onToggleDesktopCollapse}
              aria-label={isDesktopCollapsed ? "Expand conversation sidebar" : "Collapse conversation sidebar"}
              className="hidden lg:flex p-1 rounded-md text-slate-400 hover:text-slate-200 hover:bg-slate-900 transition-colors"
            >
              {isDesktopCollapsed ? (
                <ChevronRight className="h-4 w-4" />
              ) : (
                <ChevronLeft className="h-4 w-4" />
              )}
            </button>

            {/* Mobile Close Button */}
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close conversation drawer"
              className="lg:hidden p-1 rounded-md text-slate-400 hover:text-slate-200 hover:bg-slate-900 transition-colors"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* New Chat Action Button */}
        <div className="p-3">
          <button
            type="button"
            onClick={() => {
              onNewChat();
              onCloseMobile();
            }}
            title="Create new independent dialogue"
            className={`w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700/80 hover:border-cyan-500/50 text-xs font-medium transition-all shadow-sm group ${
              isDesktopCollapsed ? "lg:px-0" : ""
            }`}
          >
            <Plus className="h-4 w-4 text-cyan-400 group-hover:rotate-90 transition-transform" />
            {!isDesktopCollapsed && <span>New Chat</span>}
          </button>
        </div>

        {/* Conversation List */}
        <div className="flex-1 overflow-y-auto px-2 py-1 space-y-1 divide-y-0">
          {conversations.length === 0 ? (
            !isDesktopCollapsed && (
              <div className="px-3 py-6 text-center text-slate-400 text-xs space-y-1">
                <MessageSquare className="h-5 w-5 mx-auto text-slate-400 mb-2" />
                <p>No prior conversations.</p>
                <p className="text-[11px] text-slate-400">Ask a question to start.</p>
              </div>
            )
          ) : (
            conversations.map((conv) => {
              const isActive = conv.id === activeConversationId;
              const isConfirmingDelete = deleteConfirmId === conv.id;

              return (
                <div
                  key={conv.id}
                  onClick={() => {
                    onSelectConversation(conv.id);
                    onCloseMobile();
                  }}
                  className={`group relative flex items-center justify-between px-2.5 py-2 rounded-xl text-xs cursor-pointer transition-all ${
                    isActive
                      ? "bg-slate-900 text-cyan-300 font-medium border border-cyan-800/40 shadow-sm"
                      : "text-slate-300 hover:text-slate-100 hover:bg-slate-900/60 border border-transparent"
                  }`}
                  title={conv.title}
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <MessageSquare
                      className={`h-3.5 w-3.5 shrink-0 ${
                        isActive ? "text-cyan-400" : "text-slate-400 group-hover:text-slate-300"
                      }`}
                    />
                    {!isDesktopCollapsed && (
                      <span className="truncate max-w-[160px] tracking-tight">
                        {conv.title}
                      </span>
                    )}
                  </div>

                  {/* Actions & Delete Confirmation */}
                  {!isDesktopCollapsed && (
                    <div className="shrink-0 ml-1">
                      {isConfirmingDelete ? (
                        <div className="flex items-center gap-1 bg-rose-950/80 px-1.5 py-0.5 rounded border border-rose-800 animate-in fade-in duration-100">
                          <span className="text-[10px] text-rose-200">Del?</span>
                          <button
                            type="button"
                            onClick={(e) => handleConfirmDelete(e, conv.id)}
                            className="text-[10px] font-bold text-rose-300 hover:text-white px-1"
                            title="Confirm delete"
                          >
                            Yes
                          </button>
                          <button
                            type="button"
                            onClick={handleCancelDelete}
                            className="text-[10px] text-slate-400 hover:text-slate-200 px-1"
                            title="Cancel"
                          >
                            No
                          </button>
                        </div>
                      ) : (
                        <button
                          type="button"
                          onClick={(e) => handleDeleteClick(e, conv.id)}
                          aria-label={`Delete conversation: ${conv.title}`}
                          className="opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-rose-400 rounded transition-all focus:opacity-100"
                          title="Delete conversation"
                        >
                          <Trash2 className="h-3 w-3" />
                        </button>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>

        {/* Footer info: Local storage persistence statement */}
        {!isDesktopCollapsed && (
          <div className="p-3 border-t border-slate-800/80 text-[10px] text-slate-400 font-mono flex items-center justify-between">
            <span className="truncate">Stored locally in browser</span>
            <span className="text-slate-400">v0.1</span>
          </div>
        )}
      </aside>
    </>
  );
}
