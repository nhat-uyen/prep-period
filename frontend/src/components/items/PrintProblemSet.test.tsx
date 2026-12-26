// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { describe, expect, test } from "vitest";
import PrintProblemSet from "./PrintProblemSet";
import type { ProblemSet } from "../../types/lesson";

const problemSet: ProblemSet = {
  question: "Compute",
  instructions: "Add the numbers",
  notes: [{ type: "definition", content: "Opposites sum to zero" }],
  problems: [
    { position: 1, problem: "7 + (-7)", solution: "0" },
    { position: 2, problem: "4 - 8", solution: "-4", explanation: "Move left" },
  ],
  skills: [],
};

describe("PrintProblemSet", () => {
  test("shows the question, instructions, notes and every problem", () => {
    render(<PrintProblemSet problemSet={problemSet} />);

    expect(screen.getByText("Compute")).toBeTruthy();
    expect(screen.getByText("Add the numbers")).toBeTruthy();
    expect(screen.getByText(/Opposites sum to zero/)).toBeTruthy();
    expect(screen.getByText("7 + (-7)")).toBeTruthy();
    expect(screen.getByText("4 - 8")).toBeTruthy();
  });

  test("answers only appear when showAnswer is on", () => {
    const { rerender } = render(<PrintProblemSet problemSet={problemSet} />);
    expect(screen.queryByText("Answer:")).toBeNull();

    rerender(<PrintProblemSet problemSet={problemSet} showAnswer />);
    expect(screen.getAllByText("Answer:")).toHaveLength(2);
  });

  test("a problem's explanation is shown", () => {
    const { container } = render(<PrintProblemSet problemSet={problemSet} showExplanation />);

    expect(container.textContent).toContain("Move left");
  });

  test("a missing explanation never prints 'null' or 'undefined'", () => {
    const { container } = render(<PrintProblemSet problemSet={problemSet} />);

    expect(container.textContent).not.toMatch(/null|undefined/);
  });
});