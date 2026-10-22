"use client";

import React, { useState } from "react";
import {
  MessageSquare,
  Plus,
  Trash2,
  ChevronLeft,
  ChevronRight,
  Layers,
  X,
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
          className="fixed inset-0 z-40 bg-slate-900/30 backdrop-blur-xs lg:hidden animate-in fade-in duration-150"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      )}

      {/* Sidebar Container */}
      <aside
        aria-label="Conversation dialogue history"
        className={`fixed lg:static top-0 bottom-0 left-0 z-50 flex flex-col bg-slate-50 border-r border-slate-200 transition-all duration-200 ease-in-out ${
          isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        } ${
          isDesktopCollapsed
            ? "lg:w-14 w-72"
            : "w-64"
        }`}
      >
        {/* Sidebar Header */}
        <div className="flex items-center justify-between p-3 border-b border-slate-200">
          {!isDesktopCollapsed ? (
            <div className="flex items-center gap-2 overflow-hidden">
              <div className="h-6 w-6 rounded bg-slate-200 text-slate-700 flex items-center justify-center shrink-0">
                <Layers className="h-3.5 w-3.5" />
              </div>
              <div className="truncate">
                <span className="font-semibold text-xs tracking-tight text-slate-800">
                  Dialogues
                </span>
                <span className="ml-1 text-[11px] font-mono text-slate-500">
                  ({conversations.length})
                </span>
              </div>
            </div>
          ) : (
            <div className="mx-auto">
              <div className="h-6 w-6 rounded bg-slate-200 text-slate-700 flex items-center justify-center">
                <Layers className="h-3.5 w-3.5" />
              </div>
            </div>
          )}

          <div className="flex items-center gap-1">
            {/* Desktop Collapse Toggle */}
            <button
              type="button"
              onClick={onToggleDesktopCollapse}
              aria-label={isDesktopCollapsed ? "Expand conversation sidebar" : "Collapse conversation sidebar"}
              className="hidden lg:flex p-1 rounded text-slate-500 hover:text-slate-800 hover:bg-slate-200 transition-colors"
            >
              {isDesktopCollapsed ? (
                <ChevronRight className="h-3.5 w-3.5" />
              ) : (
                <ChevronLeft className="h-3.5 w-3.5" />
              )}
            </button>

            {/* Mobile Close Button */}
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close conversation drawer"
              className="lg:hidden p-1 rounded text-slate-500 hover:text-slate-800 hover:bg-slate-200 transition-colors"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* New Chat Action Button */}
        <div className="p-2.5">
          <button
            type="button"
            onClick={() => {
              onNewChat();
              onCloseMobile();
            }}
            title="Create new independent dialogue"
            className={`w-full flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-md bg-white hover:bg-slate-100 text-slate-800 border border-slate-300 text-xs font-medium transition-colors shadow-xs ${
              isDesktopCollapsed ? "lg:px-0" : ""
            }`}
          >
            <Plus className="h-3.5 w-3.5 text-slate-700" />
            {!isDesktopCollapsed && <span>New Chat</span>}
          </button>
        </div>

        {/* Conversation List */}
        <div className="flex-1 overflow-y-auto px-2 py-1 space-y-1">
          {conversations.length === 0 ? (
            !isDesktopCollapsed && (
              <div className="px-3 py-6 text-center text-slate-500 text-xs space-y-1">
                <MessageSquare className="h-4 w-4 mx-auto text-slate-400 mb-1.5" />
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
                  className={`group relative flex items-center justify-between px-2.5 py-1.5 rounded-md text-xs cursor-pointer transition-colors ${
                    isActive
                      ? "bg-white text-blue-900 font-medium border border-slate-200 shadow-xs"
                      : "text-slate-700 hover:text-slate-900 hover:bg-slate-100 border border-transparent"
                  }`}
                  title={conv.title}
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <MessageSquare
                      className={`h-3.5 w-3.5 shrink-0 ${
                        isActive ? "text-blue-700" : "text-slate-400 group-hover:text-slate-600"
                      }`}
                    />
                    {!isDesktopCollapsed && (
                      <span className="truncate max-w-[150px]">
                        {conv.title}
                      </span>
                    )}
                  </div>

                  {/* Actions & Delete Confirmation */}
                  {!isDesktopCollapsed && (
                    <div className="shrink-0 ml-1">
                      {isConfirmingDelete ? (
                        <div className="flex items-center gap-1 bg-rose-50 px-1.5 py-0.5 rounded border border-rose-200 text-rose-800">
                          <span className="text-[10px]">Del?</span>
                          <button
                            type="button"
                            onClick={(e) => handleConfirmDelete(e, conv.id)}
                            className="text-[10px] font-bold text-rose-700 hover:text-rose-900 px-0.5"
                            title="Confirm delete"
                          >
                            Yes
                          </button>
                          <button
                            type="button"
                            onClick={handleCancelDelete}
                            className="text-[10px] text-slate-500 hover:text-slate-700 px-0.5"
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
                          className="opacity-0 group-hover:opacity-100 p-0.5 text-slate-400 hover:text-rose-600 rounded transition-opacity focus:opacity-100"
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

        {/* Footer info */}
        {!isDesktopCollapsed && (
          <div className="p-2.5 border-t border-slate-200 text-[10px] text-slate-500 font-mono flex items-center justify-between">
            <span className="truncate">Local Storage Session</span>
            <span>v0.1</span>
          </div>
        )}
      </aside>
    </>
  );
}
