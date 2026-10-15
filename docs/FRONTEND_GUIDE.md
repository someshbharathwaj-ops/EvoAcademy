# EvoAcademy — Frontend Engineering Guide

**Document Version:** 1.0.0  
**Framework:** Next.js 14 (App Router) / React 18  
**Language:** TypeScript 5.0+  
**Styling:** Tailwind CSS 3.4  
**Directory Root:** `frontend/`  

---

## 1. Architecture & Component Hierarchy

The frontend is built using the Next.js 14 App Router with client-side component hydration (`"use client"`), delivering an educational interface designed for focused learning.

```mermaid
graph TD
    Page[app/page.tsx - Main Application Workspace]
    Page --> Header[Header: Health, Level, Drawer Toggle]
    Page --> Sidebar[ConversationSidebar: Thread List & New Chat]
    Page --> MainArea[Central Workspace Area]
    
    MainArea --> EmptyState[Empty State Hero: Intro & Prompts]
    EmptyState --> ModeSelector[TeachingModeSelector]
    EmptyState --> Examples[ExamplePrompts]

    MainArea --> ActiveChat[Active Thread View]
    ActiveChat --> MsgList[MessageList: Scroll & Loader]
    MsgList --> MsgItem[MessageItem: Card Renderer]

    MsgItem --> IntentBadges[Metadata Badges: Intent, Model, Conf]
    MsgItem --> Popover[WarningDetailsPopover]
    MsgItem --> Banner[EvidenceStatusBanner]
    MsgItem --> Markdown[MarkdownRenderer: Math & Code]
    MsgItem --> Pseudocode[CodeBlock: Pseudocode & Copy]
    MsgItem --> ActionSteps[Guided Action Steps: Clickable Buttons]
    MsgItem --> Socratic[Socratic Inquiry: Clickable Button]
    MsgItem --> CitationChips[Citation Chips: Click to Open Drawer]
    MsgItem --> FeedbackBar[Actions Bar: Copy & Thumbs Feedback]

    MainArea --> Composer[QuestionComposer: Resizing Input]
    Page --> Drawer[CitationDrawer: Slide-Over Provenance]
    Page --> AboutModal[AboutModal: Architecture Info]
```

---

## 2. Component Specifications

### 2.1 `Header` (`components/ui/Header.tsx`)
- Displays EvoAcademy logo and branding.
- **Backend Health Telemetry:** Polls `http://127.0.0.1:8000/api/v1/health` every 30 seconds. Displays a green heartbeat pill when online, a spinner when connecting, or a red alert pill if the backend service is offline.
- **Learner Difficulty Selector:** Dropdown menu allowing selection of target difficulty (`beginner`, `intermediate`, `advanced`), passing this parameter with every inquiry.
- **Mobile Drawer Toggle:** Toggles the collapsible sidebar on mobile screens (`< md`).

### 2.2 `ConversationSidebar` (`components/sidebar/ConversationSidebar.tsx`)
- Houses the thread history.
- **"New Dialogue" Button:** Creates an isolated conversation thread. Aborts any in-flight fetch request to prevent cross-dialogue race conditions.
- **Deterministic Title Generation (`generateDeterministicTitle`):** Derives clean, concise 3–5 word conversation titles from the user's initial query (e.g., *"What is NSGA-II?"* $\rightarrow$ *"What is NSGA-II"*).
- **Desktop Collapse Toggle:** Can be collapsed to a minimal icon bar for distraction-free reading.

### 2.3 `MessageItem` (`components/chat/MessageItem.tsx`)
The primary response card renderer, encapsulating all pedagogical and grounding elements:
1. **Header Metadata:** Displays intent badge (`WHAT_IS`, `CAN_I_USE`, etc.), model badge (`Qwen3 8B Grounded` or `Mock Baseline`), confidence percentage, and the collapsible `WarningDetailsPopover`.
2. **Evidence Banner:** Visually signals literature support (`STRONG`, `PARTIAL`, `NONE`) and count of verified citations.
3. **Markdown Answer:** Rendered via `MarkdownRenderer`, supporting LaTeX equations via KaTeX (e.g., $f(x) = \sum x_i^2$) and syntax-highlighted code.
4. **Structured Pedagogical Sections:** Renders expandable sub-cards for *Formal Definition*, *Pedagogical Intuition*, and *Algorithmic Significance*.
5. **Interactive Guided Action Steps:** Individual bullet items rendered as accessible buttons that transform into follow-up questions when clicked.
6. **Interactive Socratic Follow-up Inquiry:** Clickable inquiry button that populates the composer without auto-submitting.
7. **Citation Chips:** Chips indicating verified literature sources. Clicking any chip opens the `CitationDrawer`.
8. **Action Bar:** Quick one-click "Copy Answer" button and thumbs-up/thumbs-down feedback controls.

### 2.4 `QuestionComposer` (`components/chat/QuestionComposer.tsx`)
- Auto-resizing textarea scaling dynamically between 1 and 6 lines.
- **Controlled State Synchronization:** Accepts `externalQuery` and `onQueryChange` props to seamlessly reflect text populated from Socratic inquiries or action steps.
- **Keyboard Submission:** Supports <kbd>Enter</kbd> to submit and <kbd>Shift</kbd>+<kbd>Enter</kbd> for newlines.
- **Request Cancellation:** When an inference request is in-flight, renders a "Stop" button that aborts the active `fetch` signal.

### 2.5 `CitationDrawer` (`components/citations/CitationDrawer.tsx`)
A slide-over modal drawer providing full transparency into retrieved literature:
- Displays source title, authors, publication year, and source type (`textbook`, `paper`).
- Displays exact printed and PDF page ranges (via `formatPageProvenance` in `lib/utils.ts`).
- Displays the exact passage excerpt extracted from the knowledge base chunk.

---

## 3. Interactive Options & Natural Language Transformation

When learners interact with response cards, questions are dynamically formulated without requiring manual typing:

```mermaid
sequenceDiagram
    actor Learner as Learner
    participant StepBtn as Guided Action Button
    participant InqBtn as Socratic Inquiry Button
    participant Composer as QuestionComposer
    participant Page as Home (State)

    opt Clicking an Action Step
        Learner->>StepBtn: Clicks "Experiment with parameter tuning..."
        StepBtn->>Page: onSelectActionStep(actionStepToQuestion(step))
        Note over Page: actionStepToQuestion transforms imperative to natural question
        Page->>Composer: externalQuery = "Can you explain how to experiment with..."
        Composer->>Composer: focus(), scrollIntoView({ behavior: 'smooth' })
        Note over Composer: Input populated; NOT auto-submitted
    end

    opt Clicking a Socratic Inquiry
        Learner->>InqBtn: Clicks "How might the balance differ...?"
        InqBtn->>Page: onSelectInquiry(exactInquiryText)
        Page->>Composer: externalQuery = "How might the balance differ...?"
        Composer->>Composer: focus(), scrollIntoView({ behavior: 'smooth' })
        Note over Composer: Input populated; NOT auto-submitted
    end
```

### The `actionStepToQuestion` Utility (`frontend/lib/utils.ts`)
Transforms imperative action advice into well-formed natural-language questions across 15 linguistic patterns:
- `"Experiment with mutation rates..."` $\rightarrow$ `"Can you explain how to experiment with mutation rates...?"`
- `"Use diversity metrics to monitor spread..."` $\rightarrow$ `"How can I use diversity metrics to monitor spread...?"`
- `"Analyze selection pressure curves..."` $\rightarrow$ `"How do I analyze and evaluate selection pressure curves...?"`
- `"Avoid premature convergence..."` $\rightarrow$ `"Why should I avoid premature convergence, and what are the recommended alternatives?"`

---

## 4. State Management & Multi-Turn Persistence

State is managed cleanly at the page level (`frontend/app/page.tsx`) with zero external state libraries:
- **`conversations: Conversation[]`:** List of all dialogue threads.
- **`activeConversationId: string`:** Active thread ID.
- **`composerQuery: string`:** Controlled draft input state shared with `QuestionComposer`.
- **LocalStorage Sync:** Threads are saved to `localStorage` under `evoacademy_conversations_v1` on every state transition. Active thread selection is saved under `evoacademy_active_conversation_id`.
- **Race Condition Prevention:** When switching conversations or clicking "New Dialogue", any active `AbortController` is aborted immediately to avoid cross-chat pollution.

---

## 5. Frontend Testing Suite (Vitest)

All components, interactions, and utilities are verified in Vitest using React Testing Library with JSDOM:

```bash
# Run all frontend tests
npm --prefix frontend test -- --run
# Or using npx
npx --prefix frontend vitest run
```

### Test Coverage (`frontend/tests/`):
- `clickable_interactions.test.tsx` (14 tests): Socratic inquiry click, keyboard activation, action step transformation, replacement behavior, no auto-submit, and message card control preservation.
- `components.test.tsx` (8 tests): Citation drawer page formatting, evidence banners, teaching mode selector, code block copy, and markdown parsing.
- `conversation_sidebar.test.tsx` (8 tests): Thread creation, switching, deletion, mobile collapse, and title derivation.
- `warning_popover.test.tsx` (5 tests): Collapsible warning details popover behavior.
- `api.test.ts` (6 tests): API client network handling, abort signals, and error classification.
- `page.test.tsx` (4 tests): End-to-end integration flows across multiple conversation turns.
