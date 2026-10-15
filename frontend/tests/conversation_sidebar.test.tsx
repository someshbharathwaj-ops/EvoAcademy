import { describe, it, expect, vi } from "vitest";
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import {
  ConversationSidebar,
  generateDeterministicTitle,
} from "../components/sidebar/ConversationSidebar";
import { Conversation } from "../types/mentor";

describe("generateDeterministicTitle", () => {
  it("cleans question prefixes and capitalizes", () => {
    expect(generateDeterministicTitle("Explain genetic algorithms.")).toBe(
      "Genetic algorithms"
    );
    expect(generateDeterministicTitle("What is tournament selection?")).toBe(
      "Tournament selection"
    );
    expect(
      generateDeterministicTitle("Can you explain mutation in evolution strategies?")
    ).toBe("Mutation in evolution strategies");
  });

  it("handles empty or whitespace strings", () => {
    expect(generateDeterministicTitle("")).toBe("New Dialogue");
    expect(generateDeterministicTitle("   ")).toBe("New Dialogue");
  });

  it("truncates long queries cleanly without extra LLM call", () => {
    const longQuery =
      "How does multi-objective optimization balance Pareto dominance with crowding distance in high-dimensional spaces?";
    const title = generateDeterministicTitle(longQuery);
    expect(title.length).toBeLessThanOrEqual(45);
    expect(title.endsWith("...")).toBe(true);
  });
});

describe("ConversationSidebar Component", () => {
  const mockConversations: Conversation[] = [
    {
      id: "conv-1",
      title: "Genetic Algorithms Intro",
      createdAt: "2026-10-15T00:00:00.000Z",
      updatedAt: "2026-10-15T00:00:00.000Z",
      messages: [],
    },
    {
      id: "conv-2",
      title: "NSGA-II Selection",
      createdAt: "2026-10-15T01:00:00.000Z",
      updatedAt: "2026-10-15T01:00:00.000Z",
      messages: [],
    },
  ];

  it("renders conversation list and active conversation", () => {
    render(
      <ConversationSidebar
        conversations={mockConversations}
        activeConversationId="conv-1"
        onSelectConversation={vi.fn()}
        onNewChat={vi.fn()}
        onDeleteConversation={vi.fn()}
        isOpen={false}
        onCloseMobile={vi.fn()}
        isDesktopCollapsed={false}
        onToggleDesktopCollapse={vi.fn()}
      />
    );

    expect(screen.getByText("Genetic Algorithms Intro")).toBeDefined();
    expect(screen.getByText("NSGA-II Selection")).toBeDefined();
    expect(screen.getByText("(2)")).toBeDefined();
  });

  it("triggers onNewChat when New Chat button is clicked", () => {
    const onNewChat = vi.fn();
    render(
      <ConversationSidebar
        conversations={mockConversations}
        activeConversationId="conv-1"
        onSelectConversation={vi.fn()}
        onNewChat={onNewChat}
        onDeleteConversation={vi.fn()}
        isOpen={false}
        onCloseMobile={vi.fn()}
        isDesktopCollapsed={false}
        onToggleDesktopCollapse={vi.fn()}
      />
    );

    const newChatBtn = screen.getByRole("button", { name: /new chat/i });
    fireEvent.click(newChatBtn);
    expect(onNewChat).toHaveBeenCalledTimes(1);
  });

  it("triggers onSelectConversation when a conversation item is clicked", () => {
    const onSelect = vi.fn();
    render(
      <ConversationSidebar
        conversations={mockConversations}
        activeConversationId="conv-1"
        onSelectConversation={onSelect}
        onNewChat={vi.fn()}
        onDeleteConversation={vi.fn()}
        isOpen={false}
        onCloseMobile={vi.fn()}
        isDesktopCollapsed={false}
        onToggleDesktopCollapse={vi.fn()}
      />
    );

    fireEvent.click(screen.getByText("NSGA-II Selection"));
    expect(onSelect).toHaveBeenCalledWith("conv-2");
  });

  it("handles deletion confirmation flow", () => {
    const onDelete = vi.fn();
    render(
      <ConversationSidebar
        conversations={mockConversations}
        activeConversationId="conv-1"
        onSelectConversation={vi.fn()}
        onNewChat={vi.fn()}
        onDeleteConversation={onDelete}
        isOpen={false}
        onCloseMobile={vi.fn()}
        isDesktopCollapsed={false}
        onToggleDesktopCollapse={vi.fn()}
      />
    );

    const deleteBtn = screen.getByLabelText("Delete conversation: NSGA-II Selection");
    fireEvent.click(deleteBtn);

    // Confirmation prompt appears
    expect(screen.getByText("Del?")).toBeDefined();
    const yesBtn = screen.getByText("Yes");
    fireEvent.click(yesBtn);

    expect(onDelete).toHaveBeenCalledWith("conv-2");
  });

  it("toggles desktop collapse when chevron is clicked", () => {
    const onToggle = vi.fn();
    render(
      <ConversationSidebar
        conversations={mockConversations}
        activeConversationId="conv-1"
        onSelectConversation={vi.fn()}
        onNewChat={vi.fn()}
        onDeleteConversation={vi.fn()}
        isOpen={false}
        onCloseMobile={vi.fn()}
        isDesktopCollapsed={false}
        onToggleDesktopCollapse={onToggle}
      />
    );

    const toggleBtn = screen.getByLabelText("Collapse conversation sidebar");
    fireEvent.click(toggleBtn);
    expect(onToggle).toHaveBeenCalledTimes(1);
  });
});
