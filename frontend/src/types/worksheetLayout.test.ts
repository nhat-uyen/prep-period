// types/worksheetLayout.test.ts
import { describe, expect, test } from "vitest";
import {
  buildDefaultLayout, buildProblemIndex, groupItems, problemKey,
} from "./worksheetLayout";
import type { LessonDraft, Note } from "./lesson";


const lesson = (notes: Note[]) => ({
  topic: "T", grade: "5", duration_minutes: 40, title: "T",
  objectives: [], prior_knowledge: [], materials: [],
  activities: [{
    name: "Guided Practice", duration_minutes: 20,
    section: "Default",
    teacher_actions: [], teacher_prompts: [], look_fors: [], teacher_notes_prompts: [],
    problem_sets: [
      {
        question: "Add", instructions: "Find the sum", notes, skills: [],
        problems: [
          { uid: "problem-1", id: 11, problem: "1 + 1", solution: "2" },
          { uid: "problem-2", id: 12, problem: "2 + 2", solution: "4" }]
      },
      {
        question: "Subtract", instructions: "Find the difference", notes: [], skills: [],
        problems: [{ uid: "problem-3", problem: "5 - 3", solution: "2" }]
      },
    ],
  }],
}) satisfies LessonDraft;

describe("problemKey", () => {
  test("uses the real id when there is one", () => {
    expect(problemKey({ uid: "abc123", id: 7, problem: "x", solution: "y" })).toBe("abc123");
  });

  test("falls back to a position key", () => {
    expect(problemKey({ uid: "a0-s1-p2", problem: "x", solution: "y" })).toBe("a0-s1-p2");
  });
});

describe("buildProblemIndex", () => {
  test("has one entry per problem, keyed by id or position", () => {
    expect([...buildProblemIndex(lesson([])).keys()]).toEqual(["problem-1", "problem-2", "problem-3"]);
  });

  test("each entry remembers its problem set", () => {
    expect(buildProblemIndex(lesson([])).get("problem-1")?.problemSet.question).toBe("Add");
  });
});

describe("buildDefaultLayout", () => {
  const items = buildDefaultLayout(lesson([]));

  test("goes heading, set text, problems, in order", () => {
    expect(items.map((i) => i.kind)).toEqual(["text", "text", "problem", "problem", "text", "problem"]);
  });

  test("the set text starts with the question, not a number", () => {
    expect(items[1]).toMatchObject({ kind: "text", markdown: expect.stringContaining("**Add**") });
  });
});

describe("groupItems", () => {
  test("consecutive problems form one flow group; text splits them", () => {
    const groups = groupItems(buildDefaultLayout(lesson([])));

    expect(groups.map((g) => g.kind)).toEqual(["single", "single", "flow", "single", "flow"]);
    expect(groups[2].kind === "flow" && groups[2].items).toHaveLength(2);
  });
});

describe("buildDefaultLayout with notes", () => {
  const notes: Note[] = [
    { type: "definition", content: "Opposites sum to zero" },
    { type: "text", content: "Use a number line" },
  ];
  test("notes and the note lines come after the instructions and before the problems", () => {
    const items = buildDefaultLayout(lesson(notes));

    expect(items.map((i) => i.kind)).toEqual(
      ["text", "text", "text", "text", "block", "problem", "problem", "text", "problem"],
    );
  });

  test("a note keeps its label and its math", () => {
    const items = buildDefaultLayout(lesson(notes));

    expect(items[2]).toMatchObject({ kind: "text", markdown: "**Definition:** Opposites sum to zero" });
  });

  test("the block is a set of lines for the student's own notes", () => {
    const block = buildDefaultLayout(lesson(notes)).find((i) => i.kind === "block");

    expect(block).toMatchObject({ area: { type: "lines", count: 4 }, caption: "My notes" });
  });

  test("a set with no notes gets no note lines", () => {
    const items = buildDefaultLayout(lesson([]));

    expect(items.map((i) => i.kind)).toEqual(["text", "text", "problem", "problem", "text", "problem"]);
  });
});
