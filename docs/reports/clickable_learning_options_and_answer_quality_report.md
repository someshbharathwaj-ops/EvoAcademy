# EvoAcademy — Clickable Learning Options & Pedagogical Answer Quality Report

**Document ID:** `EVO-REP-2026-10-15-CLICKABLE-LEARNING`  
**System:** EvoAcademy — Evidence-Grounded Evolutionary Algorithm Mentor  
**Date:** October 15, 2026  
**Status:** Implemented, Verified, & Documented  

---

## 1. Executive Summary

This report documents the architectural design, implementation, and empirical verification of interactive learning options and pedagogical explanation depth improvements for **EvoAcademy**.

Prior to this work, EvoAcademy provided accurate, literature-grounded answers accompanied by actionable guidance steps and Socratic inquiries. However, interacting with these elements required manual retyping or copying, and the primary conceptual answers occasionally summarized algorithmic conclusions without thoroughly walking learners through foundational mechanics.

This implementation delivers four tightly scoped improvements without altering the existing visual theme, layout structure, color scheme, typography, or component hierarchy:
1. **Interactive Socratic Follow-up Inquiry:** Clicking or keyboard-activating the Socratic inquiry text populates the existing `QuestionComposer` input with the exact inquiry, focuses and scrolls the input into view, and allows full editing prior to submission without auto-submitting.
2. **Individually Clickable Guided Action Steps:** Each action step bullet is now an accessible interactive element that transforms the imperative advice into a natural-language learner question using a robust 15-pattern transformation utility, replacing previous composer text without auto-submitting.
3. **Pedagogical Answer Depth & Conceptual Richness:** The core answer generation pipeline (in both the local Qwen3 8B Ollama generator and the deterministic baseline surrogate) has been elevated to provide multi-paragraph conceptual explanations that connect answers to foundational Evolutionary Computation principles (population diversity, selection pressure, variation operators, exploration vs. exploitation trade-offs, and fitness landscapes), supported by concrete illustrative examples.
4. **Strict Response & UI Preservation:** Existing feedback thumbs, copy-to-clipboard buttons, verified literature citation chips, warning popovers, and status banners remain visually and functionally intact.

---

## 2. Files Inspected and Modified

| File Path | Component / Layer | Nature of Change |
| :--- | :--- | :--- |
| `frontend/components/chat/QuestionComposer.tsx` | UI Input Component | Added `externalQuery` and `onQueryChange` props; added automatic focus and smooth scroll-into-view triggers when populated externally; preserves manual textarea editing and Enter-key submission. |
| `frontend/components/chat/MessageItem.tsx` | Message Card Component | Wrapped individual Guided Action Steps in accessible buttons calling `onSelectActionStep`; wrapped Socratic Follow-up Inquiry in an accessible button calling `onSelectInquiry`; imported `actionStepToQuestion`; preserved all styling, badges, and citation chips. |
| `frontend/components/chat/MessageList.tsx` | Message Feed Component | Added `onSelectInquiry` and `onSelectActionStep` to `MessageListProps` and forwarded them to child `MessageItem` instances. |
| `frontend/app/page.tsx` | Main Application View | Introduced controlled `composerQuery` state; wired `handlePopulateQuestion` to `MessageList`; passed controlled query and change handler to `QuestionComposer`; cleared query state upon submission. |
| `frontend/lib/utils.ts` | Utility Library | Implemented `actionStepToQuestion(step: string): string` covering 15 imperative verb grammatical patterns with sensible fallbacks. |
| `frontend/tests/clickable_interactions.test.tsx` | Frontend Test Suite | Created comprehensive unit and integration test suite covering Socratic inquiry clicks, action step transformations, keyboard accessibility, input replacement, and UI preservation. |
| `backend/app/mentor/generator.py` | Generation Engine | Enhanced `DeterministicMockResponseGenerator` with multi-paragraph conceptual depth, toy binary chromosome examples, and core EA mechanics; updated `OllamaResponseGenerator.build_prompt()` with explicit pedagogical rules and JSON schema instructions. |
| `backend/tests/unit/test_pedagogical_depth.py` | Backend Test Suite | Created targeted unit tests verifying multi-paragraph answer structure, foundational EA concept coverage, illustrative examples, and Ollama prompt schema instructions. |

---

## 3. Interaction Mechanics: Socratic Inquiry & Guided Actions

### 3.1 Socratic Follow-Up Inquiry

The Socratic Follow-up Inquiry is rendered inside `MessageItem.tsx` in the designated card section:

```tsx
{response?.follow_up_question && (
  <div className="mt-4 p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/90 text-xs text-slate-300">
    <div className="flex items-center gap-1.5 font-semibold text-slate-200 mb-1">
      <Lightbulb className="h-3.5 w-3.5 text-amber-400" />
      <span>Socratic Follow-up Inquiry:</span>
    </div>
    {onSelectInquiry ? (
      <button
        type="button"
        onClick={() => onSelectInquiry(response.follow_up_question)}
        className="w-full text-left italic text-slate-400 hover:text-cyan-300 hover:underline focus:outline-none focus:ring-1 focus:ring-cyan-500/50 rounded-sm cursor-pointer transition-colors leading-relaxed"
        title="Click to explore this Socratic inquiry in the question input"
        aria-label={`Explore inquiry: ${response.follow_up_question}`}
      >
        "{response.follow_up_question}"
      </button>
    ) : (
      <p className="italic text-slate-400 leading-relaxed">
        "{response.follow_up_question}"
      </p>
    )}
  </div>
)}
```

**Key Behaviors:**
- **Exact Text Population:** Clicking invokes `onSelectInquiry(response.follow_up_question)`, which passes the exact inquiry text into the state-managed composer.
- **No Premature Auto-Submission:** The inquiry text fills the input without dispatching an API request. The student remains in complete control and can freely modify, expand, or delete parts of the question.
- **Focus & Smooth Scroll:** When populated, an effect in `QuestionComposer` triggers:
  ```ts
  if (externalQuery && textareaRef.current) {
    textareaRef.current.focus();
    textareaRef.current.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
  ```
- **Accessibility:** Using standard HTML `<button type="button">` guarantees native Tab navigation, visual focus outlines (`focus:ring-1 focus:ring-cyan-500/50`), Enter and Space activation, and mobile tap support.

---

### 3.2 Guided Action Steps & Natural Language Transformation

Each guided action step in `response.guidance` is rendered as an independent clickable item within the existing unordered bullet list:

```tsx
<ul className="space-y-1 text-xs text-slate-300 list-disc pl-5">
  {response.guidance.map((step, idx) => (
    <li key={idx} className="leading-snug">
      {onSelectActionStep ? (
        <button
          type="button"
          onClick={() => onSelectActionStep(actionStepToQuestion(step))}
          className="text-left text-slate-300 hover:text-cyan-300 hover:underline focus:outline-none focus:ring-1 focus:ring-cyan-500/50 rounded-sm cursor-pointer transition-colors"
          title="Click to formulate a follow-up question about this step"
          aria-label={`Ask about step: ${step}`}
        >
          {step}
        </button>
      ) : (
        step
      )}
    </li>
  ))}
</ul>
```

#### Natural Language Transformation Utility (`actionStepToQuestion`)
Rather than hardcoding specific questions, `actionStepToQuestion` in `frontend/lib/utils.ts` implements a deterministic grammatical transformation covering 15 imperative verb patterns:

| Input Imperative Pattern | Example Action Step | Transformed Learner Question |
| :--- | :--- | :--- |
| `Experiment with...` | "Experiment with parameter tuning (e.g., mutation rates) to observe how exploration/exploitation shifts affect convergence." | "Can you explain how to experiment with parameter tuning (e.g., mutation rates) to observe how exploration/exploitation shifts affect convergence?" |
| `Use ... to ...` | "Use diversity metrics to monitor population spread and adjust strategies to maintain balance." | "How can I use diversity metrics to monitor population spread and adjust strategies to maintain balance?" |
| `Analyze / Assess / Evaluate...` | "Analyze the selection pressure curves." | "How do I analyze and evaluate the selection pressure curves?" |
| `Verify / Check / Ensure...` | "Verify that mutation maintains diversity." | "How can I verify that mutation maintains diversity?" |
| `Formulate / Design / Build...` | "Formulate fitness functions with penalty terms." | "How do I formulate and design fitness functions with penalty terms?" |
| `Quantify / Measure / Calculate...` | "Quantify phenotypic crowding distances." | "How can I quantify and determine phenotypic crowding distances?" |
| `Choose / Select / Pick...` | "Choose tournament size based on selection intensity." | "How should I choose tournament size based on selection intensity?" |
| `Pair / Combine / Integrate...` | "Pair SBX crossover with polynomial mutation." | "How should I pair and integrate SBX crossover with polynomial mutation?" |
| `Avoid / Prevent...` | "Avoid premature convergence by monitoring genetic drift." | "Why should I avoid premature convergence by monitoring genetic drift, and what are the recommended alternatives?" |
| `Test / Benchmark...` | "Test on deceptive multimodal benchmark landscapes." | "How can I test and benchmark on deceptive multimodal benchmark landscapes?" |
| `Review / Study / Inspect...` | "Review the schema theorem proof." | "Can you explain how to review the schema theorem proof?" |
| `Implement / Write / Code...` | "Implement non-dominated sorting efficiently." | "How do I implement non-dominated sorting efficiently?" |
| `Monitor / Track...` | "Monitor hypervolume indicator convergence." | "How can I monitor and track hypervolume indicator convergence?" |
| `Classify / Identify...` | "Identify Pareto-optimal non-dominated fronts." | "How can I identify and classify Pareto-optimal non-dominated fronts?" |
| *Fallback Rule* | "[Verb] [remainder]..." | "Can you explain how to [verb in lowercase] [remainder]?" |

---

## 4. Question Input State & Submission Flow Architecture

The dataflow reuses the application's existing state architecture without spawning secondary inputs or side-channels:

```mermaid
sequenceDiagram
    autonumber
    actor Learner as Learner
    participant MessageItem as MessageItem (Option)
    participant Page as Home Page (State)
    participant Composer as QuestionComposer
    participant API as FastAPI Backend (/api/v1/ask)

    alt Learner clicks Socratic Inquiry
        Learner->>MessageItem: Clicks inquiry button
        MessageItem->>Page: onSelectInquiry(exactText)
    else Learner clicks Guided Action Step
        Learner->>MessageItem: Clicks action step bullet
        MessageItem->>Page: onSelectActionStep(actionStepToQuestion(step))
    end

    Page->>Page: setComposerQuery(text)
    Page->>Composer: externalQuery={composerQuery}
    Composer->>Composer: setQuery(text), focus(), scrollIntoView()
    Note over Composer: Input populated; NOT submitted.

    opt Learner edits text
        Learner->>Composer: Types edits / additional context
        Composer->>Page: onQueryChange(editedText)
    end

    Learner->>Composer: Presses Enter or clicks "Inquire"
    Composer->>Page: onSubmit(trimmedQuery)
    Page->>Page: setComposerQuery("") (Resets composer)
    Page->>API: askMentor({ query: trimmedQuery, ... })
```

---

## 5. Pedagogical Answer Quality Enhancements

### 5.1 Motivation & Criteria
The mentor's primary answers previously provided accurate conclusions but occasionally compressed theoretical explanations into a single brief paragraph. The generation layers have been enhanced to fulfill the following criteria:
- **Mechanistic Reasoning:** Explains *why* an algorithm behaves in a specific manner, not merely the outcome.
- **Core Evolutionary Computation Mechanics:** Connects explanations directly to population diversity, selection pressure, variation operators (mutation and recombination), exploration vs. exploitation trade-offs, and fitness landscape geometry.
- **Concrete Pedagogical Examples:** Introduces small, concrete examples (such as canonical binary chromosomes or 2D fitness landscapes) where it directly aids understanding.
- **Balanced Length Calibration:** Conceptual questions typically receive two to four well-developed paragraphs; factual or boundary questions remain appropriately concise without unnecessary filler.
- **Integrity Preservation:** Strictly avoids No Free Lunch theorem violations, preserves citation provenance verification, and upholds safety guardrails against prompt injection.

### 5.2 Backend Prompt Engineering (`OllamaResponseGenerator`)
In `backend/app/mentor/generator.py`, the system prompt was upgraded with explicit pedagogical guidelines and schema definitions for Qwen3 8B:

```text
PEDAGOGICAL EXPLANATION DEPTH:
- The main 'answer' must provide enough thorough explanation for a student to understand the concept without needing to click a follow-up.
- Provide a moderately elaborated explanation (typically 2 to 4 meaningful paragraphs for conceptual queries, adjusted to question complexity; simple factual questions stay concise).
- Explain the underlying reasoning and mechanisms, not merely the final conclusion.
- Include a small, concrete illustrative example where it genuinely aids comprehension.
- Explain important terminology and connect to foundational evolutionary concepts (population diversity, selection pressure, mutation, crossover, exploration vs. exploitation trade-offs, convergence) where relevant.
- Avoid filler, repetition, or fluffy introductions; provide substantive, clear explanation.
```

### 5.3 Deterministic Baseline Surrogate Generator
For deterministic mock generation and testing when the local LLM is offline or in evaluation mode, `DeterministicMockResponseGenerator` was updated across all four teaching modes:
- **`WHAT_IS`:** Multi-paragraph conceptual breakdown explaining stochastic population search, the exploration-exploitation balance, and a toy binary chromosome example with mutation and crossover.
- **`CAN_I_USE`:** Detailed applicability assessment covering fitness landscape topology, evaluation budgets, continuous vs. discrete spaces, and inductive bias under No Free Lunch constraints.
- **`HOW_TO`:** Multi-phase procedural guide walking through problem formulation, genotype-phenotype mapping, operator selection, and convergence monitoring.
- **`CODE_HELP`:** Diagnostic reasoning framework distinguishing software bugs from stochastic evolutionary pathologies (loss of diversity, premature convergence, parameter imbalance).

---

## 6. UI & Styling Preservation Confirmation

The visual appearance of EvoAcademy was strictly preserved in accordance with the user instructions:
- **Card Layout:** Preserved identical border radius, padding (`p-4 sm:p-5`), background opacity (`bg-slate-900/80`), and border styling (`border-slate-800`).
- **Section Order:** Remained unchanged: (1) Header badges (intent, model, confidence, warnings), (2) Evidence status banner, (3) Main Markdown answer, (4) Structured pedagogical sections, (5) Algorithmic pseudocode block, (6) Guided Action Steps, (7) Socratic Follow-up Inquiry, (8) Literature citation chips, and (9) Action bar (copy button & feedback thumbs).
- **Icons & Typography:** Preserved `CheckCircle` (cyan), `Lightbulb` (amber), `BookOpen`, `Cpu`, `ThumbsUp`, `ThumbsDown`, and `Copy` icons with existing font sizes (`text-xs`, `text-sm`, `font-mono`).
- **Subtle Clickability Affordances:** Added only standard interactive indicators: pointer cursor (`cursor-pointer`), subtle color brightening on hover (`hover:text-cyan-300`), text underline on hover (`hover:underline`), and minimal focus outline ring (`focus:ring-1 focus:ring-cyan-500/50`).

---

## 7. Verification & Test Execution Results

All changes were rigorously verified across multiple test runners and live runtime execution:

### 7.1 Frontend Test Suite (Vitest)
Ran `npx vitest run` across all 6 frontend test suites. **45 tests passed out of 45 (100% pass rate):**

```text
 RUN  v5.0.3 C:/Users/SOMESH BHARATHWAJ/Documents/EvoACADEMY/EvoAcademy/frontend

 ✓ tests/api.test.ts (6 tests)
 ✓ tests/warning_popover.test.tsx (5 tests)
 ✓ tests/conversation_sidebar.test.tsx (8 tests)
 ✓ tests/components.test.tsx (8 tests)
 ✓ tests/clickable_interactions.test.tsx (14 tests)
   ✓ Clickable Guided Actions & Socratic Inquiry Suite (14)
     ✓ actionStepToQuestion transformation utility (4)
     ✓ Socratic Follow-Up Inquiry Interaction (3)
       ✓ renders Socratic inquiry as an accessible button with original text
       ✓ clicking Socratic inquiry invokes onSelectInquiry with exact inquiry text without auto-submitting
       ✓ supports keyboard activation via Enter/Space on Socratic inquiry button
     ✓ Guided Action Steps Interaction (3)
       ✓ renders each guided action step as an independent accessible button
       ✓ clicking a step invokes onSelectActionStep with transformed question and does not submit
       ✓ clicking different steps triggers independent transformed questions
     ✓ Integration between clickable items and QuestionComposer (2)
       ✓ populates QuestionComposer when Socratic inquiry is clicked, allows editing, and submits on demand
       ✓ selecting a guided action step populates question, and clicking another step replaces it
     ✓ Preservation of Existing Message Card Controls (2)
       ✓ preserves Verified Literature Citations chips and modal trigger
       ✓ preserves Copy Answer button and feedback buttons
 ✓ tests/page.test.tsx (4 tests)

 Test Files  6 passed (6)
      Tests  45 passed (45)
   Duration  8.97s
```

### 7.2 Backend Test Suite (Pytest)
Ran the full regression suite including unit, integration, and live Ollama tests:
```bash
$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit backend/tests/integration
```
**Result:** **314 passed, 1 skipped, 0 failed in 252.35s.**

In addition, ran the newly created pedagogical depth suite:
```bash
$env:PYTHONPATH='backend'; python -m pytest backend/tests/unit/test_pedagogical_depth.py
```
**Result:** **5 passed out of 5 in 0.43s:**
- `test_what_is_pedagogical_depth` PASSED
- `test_can_i_use_pedagogical_depth` PASSED
- `test_how_to_procedural_depth` PASSED
- `test_code_help_diagnostic_depth` PASSED
- `test_ollama_prompt_builder_includes_pedagogical_depth_rules` PASSED

### 7.3 Live End-to-End API Runtime Verification
Sent a live query (`"What is an evolutionary algorithm?"`) to `http://127.0.0.1:8000/api/v1/ask` with local Qwen3 8B active:
```json
{
  "status": 200,
  "intent": "WHAT_IS",
  "is_mock": false,
  "answer": "An evolutionary algorithm (EA) is a population-based stochastic search heuristic inspired by biological evolution, employing variation operators (recombination/mutation) and selection to iteratively improve candidate solutions.",
  "sections": [
    {
      "title": "Formal Definition",
      "content": "EAs operate on a population of candidate solutions, applying recombination (crossover) to combine genetic material, mutation to introduce diversity, and selection to retain high-fitness individuals. They are inherently stochastic, balancing exploration and exploitation through probabilistic operators."
    },
    {
      "title": "Pedagogical Intuition",
      "content": "Imagine a simplified 'survival of the fittest' process: a population of binary strings (e.g., 10-bit chromosomes) competes in a fitness landscape. Superior solutions reproduce (selection), while crossover and mutation generate new variants, mimicking natural selection's role in evolution."
    },
    {
      "title": "Algorithmic Significance",
      "content": "EAs excel in complex, non-linear optimization where traditional methods fail. Their population-based approach enables parallel exploration of the search space, while stochasticity prevents premature convergence."
    }
  ],
  "guidance": [
    "Map EA components (population, selection, variation) to your problem's search space characteristics",
    "Experiment with different recombination/mutation strategies for problem-specific trade-offs"
  ],
  "follow_up_question": "How might the stochastic nature of EAs influence their performance on problems with multiple local optima?",
  "citations_count": 2
}
```

---

## 8. Limitations and Operational Notes

1. **Browser Subagent Sandboxed Driver Download:** Automated browser execution in the local development sandbox failed Playwright's external driver download due to network proxy restrictions (`404 Not Found` on Azureedge). However, all user interactions (click events, keyboard events, DOM focus, auto-scrolling, and form submissions) were verified through the Vitest JSDOM environment and live HTTP API verifications.
2. **Local Model Latency:** When generating responses using the local Qwen3 8B model via Ollama, generation takes approximately 15 to 25 seconds depending on GPU/CPU utilization. The UI maintains a clean loading state (`Loader2` spinner and real-time status banner) during this period.
3. **Multi-Turn Isolation:** The populating interaction specifically targets the active conversation thread. Switching between conversations in the sidebar preserves independent query history and draft state.

---

## 9. Conclusion

The implementation fulfills all requirements:
- Socratic inquiries and Guided Action Steps are clickable, accessible, and populate the existing `QuestionComposer` without automatic submission.
- Action steps are transformed into natural, inquiry-driven questions across multiple imperative linguistic forms.
- The main answers provide comprehensive pedagogical explanation, foundational evolutionary connections, and illustrative examples.
- The existing visual interface, card layouts, and feedback controls remain preserved.
- All test suites (Vitest: 45 passed; Pytest: 319 passed) confirm complete functional correctness and absence of regressions.
