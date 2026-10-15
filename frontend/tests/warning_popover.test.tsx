import { describe, it, expect } from "vitest";
import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import { WarningDetailsPopover } from "../components/response/WarningDetailsPopover";

describe("WarningDetailsPopover", () => {
  it("renders null when warnings array is empty", () => {
    const { container } = render(<WarningDetailsPopover warnings={[]} />);
    expect(container.firstChild).toBeNull();
  });

  it("renders compact warning trigger when warnings are present", () => {
    const warnings = [
      "Insufficient direct literature evidence for specific query.",
      "Avoid assuming parameters generalize across different problem domains.",
    ];
    render(<WarningDetailsPopover warnings={warnings} />);

    const button = screen.getByRole("button", { name: /evidence and caution notes/i });
    expect(button).toBeDefined();
    expect(button.textContent).toContain("2 Caution Notes");
    expect(button.getAttribute("aria-expanded")).toBe("false");
  });

  it("expands dialog on click and displays all warning messages", () => {
    const warnings = [
      "Insufficient direct literature evidence.",
      "Validate results with multiple benchmark problems.",
    ];
    render(<WarningDetailsPopover warnings={warnings} />);

    const button = screen.getByRole("button", { name: /evidence and caution notes/i });
    fireEvent.click(button);

    expect(button.getAttribute("aria-expanded")).toBe("true");
    const dialog = screen.getByRole("dialog");
    expect(dialog).toBeDefined();
    expect(screen.getByText("Insufficient direct literature evidence.")).toBeDefined();
    expect(screen.getByText("Validate results with multiple benchmark problems.")).toBeDefined();
  });

  it("dismisses popover when Escape key is pressed", () => {
    const warnings = ["Cautionary caveat note."];
    render(<WarningDetailsPopover warnings={warnings} />);

    const button = screen.getByRole("button", { name: /evidence and caution notes/i });
    fireEvent.click(button);
    expect(screen.getByRole("dialog")).toBeDefined();

    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(button.getAttribute("aria-expanded")).toBe("false");
  });

  it("dismisses popover when close icon button is clicked", () => {
    const warnings = ["Cautionary caveat note."];
    render(<WarningDetailsPopover warnings={warnings} />);

    const button = screen.getByRole("button", { name: /evidence and caution notes/i });
    fireEvent.click(button);
    expect(screen.getByRole("dialog")).toBeDefined();

    const closeBtn = screen.getByRole("button", { name: /dismiss caution notes/i });
    fireEvent.click(closeBtn);
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
