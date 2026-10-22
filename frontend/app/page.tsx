"use client";

import React, { useState, useEffect, useRef } from "react";
import { Header } from "@/components/ui/Header";
import { TeachingModeSelector } from "@/components/chat/TeachingModeSelector";
import { ExamplePrompts } from "@/components/chat/ExamplePrompts";
import { MessageList } from "@/components/chat/MessageList";
import { QuestionComposer } from "@/components/chat/QuestionComposer";
import { CitationDrawer } from "@/components/citations/CitationDrawer";
import { AboutModal } from "@/components/ui/AboutModal";
import {
  ConversationSidebar,
  generateDeterministicTitle,
} from "@/components/sidebar/ConversationSidebar";
import {
  ChatMessage,
  ChatMessageInput,
  CitationResponse,
  Conversation,
  HealthResponse,
  IntentType,
} from "@/types/mentor";
import { askMentor, checkBackendHealth, ApiError } from "@/lib/api";
import { AlertTriangle, RefreshCw } from "lucide-react";

const STORAGE_KEY = "evoacademy_conversations_v1";
const ACTIVE_CONV_KEY = "evoacademy_active_conversation_id";

function createNewConversation(idSuffix: string = ""): Conversation {
  const id = `conv-${Date.now()}${idSuffix}`;
  return {
    id,
    title: "New Dialogue",
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    messages: [],
  };
}

export default function Home() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);
  const [difficulty, setDifficulty] = useState<"beginner" | "intermediate" | "advanced">("beginner");
  const [activeCitation, setActiveCitation] = useState<CitationResponse | null>(null);
  const [isCitationDrawerOpen, setIsCitationDrawerOpen] = useState(false);
  const [isAboutOpen, setIsAboutOpen] = useState(false);
  const [lastDetectedIntent, setLastDetectedIntent] = useState<IntentType | null>(null);

  // Sidebar responsive states
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);
  const [isDesktopCollapsed, setIsDesktopCollapsed] = useState(false);

  // Controlled QuestionComposer state for clickable learning options
  const [composerQuery, setComposerQuery] = useState("");

  const handlePopulateQuestion = (text: string) => {
    setComposerQuery(text);
  };

  // Backend Health Telemetry
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthLoading, setHealthLoading] = useState(true);
  const [healthError, setHealthError] = useState<string | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);
  const activeConversationIdRef = useRef<string>("");
  activeConversationIdRef.current = activeConversationId;

  // 1. Initial Load from localStorage
  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      const savedActiveId = localStorage.getItem(ACTIVE_CONV_KEY);
      if (stored) {
        const parsed: Conversation[] = JSON.parse(stored);
        if (Array.isArray(parsed) && parsed.length > 0) {
          setConversations(parsed);
          const activeExists = savedActiveId && parsed.some((c) => c.id === savedActiveId);
          setActiveConversationId(activeExists ? savedActiveId : parsed[0].id);
          return;
        }
      }
    } catch {
      // LocalStorage access restricted or invalid JSON
    }

    // Default conversation if storage empty
    const initialConv = createNewConversation();
    setConversations([initialConv]);
    setActiveConversationId(initialConv.id);
  }, []);

  // 2. Persist to localStorage on changes
  useEffect(() => {
    if (conversations.length > 0) {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations));
      } catch {
        // Storage quota exceeded or disabled
      }
    }
  }, [conversations]);

  useEffect(() => {
    if (activeConversationId) {
      try {
        localStorage.setItem(ACTIVE_CONV_KEY, activeConversationId);
      } catch {
        // Ignored
      }
    }
  }, [activeConversationId]);

  // 3. Health Heartbeat
  useEffect(() => {
    let mounted = true;
    const fetchHealth = async () => {
      setHealthLoading(true);
      try {
        const res = await checkBackendHealth();
        if (mounted) {
          setHealth(res);
          setHealthError(null);
        }
      } catch (err: unknown) {
        if (mounted) {
          setHealth(null);
          setHealthError(
            err instanceof Error ? err.message : "Failed to reach backend"
          );
        }
      } finally {
        if (mounted) setHealthLoading(false);
      }
    };

    fetchHealth();
    const interval = setInterval(fetchHealth, 30000);
    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, []);

  // Derive active conversation and messages
  const activeConversation =
    conversations.find((c) => c.id === activeConversationId) ||
    conversations[0] ||
    createNewConversation();

  const messages = activeConversation ? activeConversation.messages : [];

  const handleOpenCitation = (citation: CitationResponse) => {
    setActiveCitation(citation);
    setIsCitationDrawerOpen(true);
  };

  const handleCloseCitation = () => {
    setIsCitationDrawerOpen(false);
    setActiveCitation(null);
  };

  // Conversation Management Handlers
  const handleNewChat = () => {
    // Safely abort in-flight request if present
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsLoading(false);
    }
    const freshConv = createNewConversation();
    setConversations((prev) => [freshConv, ...prev]);
    setActiveConversationId(freshConv.id);
    setLastDetectedIntent(null);
  };

  const handleSelectConversation = (convId: string) => {
    if (convId === activeConversationId) return;
    // Abort active request to prevent cross-chat race condition
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsLoading(false);
    }
    setActiveConversationId(convId);
    setLastDetectedIntent(null);
  };

  const handleDeleteConversation = (convId: string) => {
    setConversations((prev) => {
      const filtered = prev.filter((c) => c.id !== convId);
      if (filtered.length === 0) {
        const fresh = createNewConversation();
        setActiveConversationId(fresh.id);
        return [fresh];
      }
      if (activeConversationId === convId) {
        setActiveConversationId(filtered[0].id);
      }
      return filtered;
    });
  };

  const handleAskQuestion = async (queryText: string) => {
    if (!queryText.trim() || isLoading) return;

    setComposerQuery("");

    const currentConvId = activeConversationIdRef.current;
    const targetConv = conversations.find((c) => c.id === currentConvId);
    if (!targetConv) return;

    const userMessageId = `user-${Date.now()}`;
    const userMessage: ChatMessage = {
      id: userMessageId,
      role: "user",
      content: queryText,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      queryRequest: {
        query: queryText,
        difficulty_level: difficulty,
        conversation_id: currentConvId,
      },
    };

    // Format prior conversation turns (excluding errors)
    const priorHistory: ChatMessageInput[] = targetConv.messages
      .filter((m) => !m.isError && m.content)
      .map((m) => ({
        role: m.role,
        content: m.content,
      }));

    // Optimistically append user message to target conversation
    setConversations((prev) =>
      prev.map((c) => {
        if (c.id === currentConvId) {
          const isFirstQuery = c.messages.length === 0 || c.title === "New Dialogue";
          const newTitle = isFirstQuery ? generateDeterministicTitle(queryText) : c.title;
          return {
            ...c,
            title: newTitle,
            updatedAt: new Date().toISOString(),
            messages: [...c.messages, userMessage],
          };
        }
        return c;
      })
    );

    setIsLoading(true);
    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const response = await askMentor(
        {
          query: queryText,
          difficulty_level: difficulty,
          conversation_id: currentConvId,
          history: priorHistory,
        },
        controller.signal
      );

      // Only update intent telemetry if user is still in the same conversation
      if (activeConversationIdRef.current === currentConvId) {
        setLastDetectedIntent(response.intent);
      }

      const assistantMessage: ChatMessage = {
        id: `assistant-${response.response_id || Date.now()}`,
        role: "assistant",
        content: response.answer,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        queryRequest: {
          query: queryText,
          difficulty_level: difficulty,
          conversation_id: currentConvId,
        },
        queryResponse: response,
      };

      // Safely append assistant message strictly to target conversation
      setConversations((prev) =>
        prev.map((c) =>
          c.id === currentConvId
            ? {
                ...c,
                updatedAt: new Date().toISOString(),
                messages: [...c.messages, assistantMessage],
              }
            : c
        )
      );
    } catch (err: unknown) {
      // Ignore user-aborted switch requests
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }

      let errorMsg = "An unexpected error occurred while communicating with the mentor backend.";
      let errorType: "model_unavailable" | "backend_unavailable" | "timeout" | "generic" = "generic";

      if (err instanceof ApiError) {
        errorMsg = err.message;
        errorType = err.errorType;
      } else if (err instanceof Error) {
        errorMsg = err.message;
      }

      const errorMessage: ChatMessage = {
        id: `error-${Date.now()}`,
        role: "assistant",
        content: errorMsg,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        isError: true,
        error: errorMsg,
        errorType,
        queryRequest: {
          query: queryText,
          difficulty_level: difficulty,
          conversation_id: currentConvId,
        },
      };

      setConversations((prev) =>
        prev.map((c) =>
          c.id === currentConvId
            ? {
                ...c,
                updatedAt: new Date().toISOString(),
                messages: [...c.messages, errorMessage],
              }
            : c
        )
      );
    } finally {
      setIsLoading(false);
      abortControllerRef.current = null;
    }
  };

  const handleCancelActiveRequest = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsLoading(false);
    }
  };

  const handleRetry = (messageId: string) => {
    const errorIdx = messages.findIndex((m) => m.id === messageId);
    if (errorIdx > 0) {
      const prevUserMsg = messages[errorIdx - 1];
      if (prevUserMsg && prevUserMsg.role === "user") {
        handleAskQuestion(prevUserMsg.content);
      }
    }
  };

  const handleClearCurrentConversation = () => {
    setConversations((prev) =>
      prev.map((c) =>
        c.id === activeConversationId
          ? { ...c, messages: [], updatedAt: new Date().toISOString() }
          : c
      )
    );
    setLastDetectedIntent(null);
  };

  return (
    <div className="flex flex-col h-screen bg-slate-50 text-slate-900 font-sans selection:bg-blue-100 selection:text-blue-900 overflow-hidden">
      {/* Primary Navigation & Telemetry Header */}
      <Header
        health={health}
        healthLoading={healthLoading}
        healthError={healthError}
        difficulty={difficulty}
        onDifficultyChange={setDifficulty}
        onOpenAbout={() => setIsAboutOpen(true)}
        onToggleSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
      />

      {/* Main Dual-Pane Workspace */}
      <div className="flex flex-1 overflow-hidden">
        {/* Dedicated Sidebar Chat Interface */}
        <ConversationSidebar
          conversations={conversations}
          activeConversationId={activeConversationId}
          onSelectConversation={handleSelectConversation}
          onNewChat={handleNewChat}
          onDeleteConversation={handleDeleteConversation}
          isOpen={isMobileSidebarOpen}
          onCloseMobile={() => setIsMobileSidebarOpen(false)}
          isDesktopCollapsed={isDesktopCollapsed}
          onToggleDesktopCollapse={() => setIsDesktopCollapsed(!isDesktopCollapsed)}
        />

        {/* Central Learning Content Area */}
        <main className="flex-1 flex flex-col min-w-0 max-w-5xl mx-auto overflow-hidden">
          {/* Backend Offline Warning Banner if connection drops */}
          {healthError && !healthLoading && (
            <div className="mx-4 mt-3 p-3 rounded-md bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center justify-between shadow-xs">
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-rose-600 shrink-0" />
                <span>
                  <strong>Backend Disconnected:</strong> {healthError}. Ensure the FastAPI service is running on <code>http://127.0.0.1:8000</code>.
                </span>
              </div>
              <button
                onClick={() => checkBackendHealth().then(setHealth).catch(() => {})}
                className="px-2.5 py-1 rounded bg-rose-100 hover:bg-rose-200 text-rose-800 border border-rose-200 font-medium text-[11px] flex items-center gap-1 transition-colors shrink-0 ml-3"
                type="button"
              >
                <RefreshCw className="h-3 w-3" />
                <span>Check Again</span>
              </button>
            </div>
          )}

          {/* Initial Empty State Hero when active dialogue has no messages */}
          {messages.length === 0 ? (
            <div className="flex-1 overflow-y-auto px-4 lg:px-8 py-4 flex flex-col">
              <div className="my-auto space-y-4">
              {/* Hero Domain Intro */}
              <div className="text-center max-w-2xl mx-auto my-3 space-y-2">
                <h2 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-900">
                  Master Evolutionary Algorithms with an Evidence-Grounded AI Mentor
                </h2>

                <p className="text-sm text-slate-600 leading-relaxed">
                  Ask questions about Genetic Algorithms, Evolution Strategies, Differential Evolution, and NSGA-II. Multi-turn dialogue maintains context within each chat while keeping separate conversations completely isolated.
                </p>
              </div>

              {/* Teaching Mode Selector Overview */}
              <div className="my-2">
                <TeachingModeSelector
                  lastDetectedIntent={lastDetectedIntent}
                  onSelectTemplateIntent={(intent) => {
                    if (intent === "WHAT_IS") handleAskQuestion("What is the general scheme of an Evolutionary Algorithm?");
                    if (intent === "CAN_I_USE") handleAskQuestion("When should I use an Evolution Strategy instead of a Genetic Algorithm?");
                    if (intent === "HOW_TO") handleAskQuestion("Walk me through the non-dominated sorting procedure in NSGA-II step by step.");
                    if (intent === "CODE_HELP") handleAskQuestion("Help me debug premature convergence in my genetic algorithm.");
                  }}
                />
              </div>

              {/* Clickable Example Inquiry Prompts */}
              <ExamplePrompts onSelectPrompt={handleAskQuestion} />
              </div>
            </div>
          ) : (
            /* Multi-Turn Conversation Thread */
            <div className="flex-1 flex flex-col overflow-hidden">
              <div className="px-4 lg:px-8 py-2 border-b border-slate-200 bg-white flex items-center justify-between text-xs text-slate-600">
                <div className="flex items-center gap-2 truncate">
                  <span className="font-medium text-slate-900 truncate max-w-[240px] sm:max-w-md">
                    {activeConversation.title}
                  </span>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200 shrink-0">
                    {messages.length} {messages.length === 1 ? "turn" : "turns"}
                  </span>
                </div>
                <button
                  onClick={handleClearCurrentConversation}
                  className="text-[11px] text-slate-500 hover:text-slate-800 transition-colors shrink-0"
                  type="button"
                >
                  Clear Dialogue
                </button>
              </div>

              <MessageList
                messages={messages}
                isLoading={isLoading}
                onOpenCitation={handleOpenCitation}
                onRetry={handleRetry}
                onSelectInquiry={handlePopulateQuestion}
                onSelectActionStep={handlePopulateQuestion}
              />
            </div>
          )}

          {/* Central Question Composer */}
          <QuestionComposer
            isLoading={isLoading}
            onSubmit={handleAskQuestion}
            onCancel={handleCancelActiveRequest}
            externalQuery={composerQuery}
            onQueryChange={setComposerQuery}
          />
        </main>
      </div>

      {/* Slide-over Citation & Provenance Detail Drawer */}
      <CitationDrawer
        citation={activeCitation}
        isOpen={isCitationDrawerOpen}
        onClose={handleCloseCitation}
      />

      {/* About & Knowledge Base Modal */}
      <AboutModal
        isOpen={isAboutOpen}
        onClose={() => setIsAboutOpen(false)}
      />
    </div>
  );
}
