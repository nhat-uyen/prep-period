// @vitest-environment jsdom

import { describe, expect, test } from "vitest";
import { render, screen } from "@testing-library/react";
import type { LessonDraft } from "../../types/lesson";
import TeacherLessonView from "./TeacherLessonView";

const lesson: LessonDraft = {
  topic: "Integers",
  grade: "5",
  duration_minutes: 40,
  title: "Integer Adventures",
  objectives: [],
  prior_knowledge: [],
  materials: [],
  activities: [
    {
      name: "Warm up",
      duration_minutes: 8,
      section: "warm_up",
      teacher_actions: ["Ask students to define negatives"],
      teacher_prompts: [],
      look_fors: ["Students pick the right direction"],
      teacher_notes_prompts: [],
      problem_sets: [
        {
          question: "Compute",
          instructions: "Add",
          notes: [],
          problems: [{ position: 1, problem: "7 + (-7)", solution: "0" }],
          skills: [],
        },
      ],
    },
  ],
};

describe("TeacherLessonView", () => {
  test("show look-fors", () => {
    render(<TeacherLessonView lesson={lesson} />);
    expect(screen.getByText("Students pick the right direction")).toBeTruthy();
  });

  test("does not print 'null' or 'undefined' for a missing explanation", () => {
    render(<TeacherLessonView lesson={lesson} />);
    expect(screen.queryByText(/null|undefined/)).toBeNull();
    expect(screen.queryByText(/Explanation/)).toBeNull();
  });

});
