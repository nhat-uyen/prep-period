import { describe, expect, it } from "vitest";
import type { ProblemSet } from "../types/lesson";
import pickResponseArea from "./assignResponseArea";

describe("assignResponseArea", () => {
  it("matches a grid from the instructions", () => {
    const problemSet = { question: "$y = 2x + 1$", instructions: "Graph the line.", };
    expect(pickResponseArea(problemSet as ProblemSet).type).toBe("grid");
  });
});
