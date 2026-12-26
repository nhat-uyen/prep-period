import { notesMarkdown } from "../utils/noteMarkdown";
import type { LessonDraft, Problem, ProblemSet } from "./lesson";
import type { WorksheetItem } from "./print";

// Derived from Lesson type so this works whatever the problem type is called
export type ProblemRef = { problem: Problem; problemSet: ProblemSet }

export type ProblemId = string;

export const problemKey = (problem: Problem): ProblemId => problem.uid;

// use for building an index of problems in preview bc problems are not saved do not have a stable id yet
export function buildProblemIndex(lesson: LessonDraft): Map<ProblemId, ProblemRef> {
  const index = new Map<ProblemId, ProblemRef>();
  lesson.activities.forEach((activity) =>
    activity.problem_sets.forEach((problemSet) =>
      problemSet.problems.forEach((problem) =>
        index.set(problemKey(problem), { problem, problemSet }),
      ),
    ),
  );
  return index;
}

const NOTE_LINES = 4;

// lesson with no customization from users would just look like how it is generated with default print settings
export function buildDefaultLayout(lesson: LessonDraft): WorksheetItem[] {
  const items: WorksheetItem[] = [];
  lesson.activities.forEach((activity) => {
    items.push({ kind: "text", variant: "heading", markdown: activity.name });
    activity.problem_sets.forEach((problemSet) => {
      items.push({ kind: "text", variant: "body", markdown: `**${problemSet.question}**  ${problemSet.instructions}` });

      const notes = problemSet.notes ?? [];
      if (notes.length > 0) {
        items.push({ kind: "text", variant: "body", markdown: notesMarkdown(notes, "Notes:") });
        items.push({ kind: "block", area: { type: "lines", count: NOTE_LINES }, caption: "My notes" });
      }

      problemSet.problems.forEach((problem) => {
        items.push({ kind: "problem", problem_uid: problemKey(problem) })
      })
    });
  });
  return items;
}

// Consecutive problems/blocks form one "flow" group, which is what the one- or two-column setting applies to. Text and page breaks span the full width
export type ItemGroup =
  | { kind: "flow"; items: WorksheetItem[] }
  | { kind: "single"; item: WorksheetItem };

export function groupItems(items: WorksheetItem[]): ItemGroup[] {
  const groups: ItemGroup[] = [];
  for (const item of items) {
    if (item.kind === "problem" || item.kind === "block") {
      const last = groups[groups.length - 1];   // this allows the problem or block to continued to be added if their previous item is of the same kind 
      if (last?.kind === "flow") {
        last.items.push(item)
      }
      else {
        groups.push({ kind: "flow", items: [item] })
      }
    } else {
      groups.push({ kind: "single", item })
    }
  }
  return groups;
}


// ----------------Example for groupItems function
// Input
//
// const items: WorksheetItem[] = [
//   { kind: "text", variant: "heading", markdown: "Warm-up" },
//   { kind: "problem", problem_id: 1 },
//   { kind: "problem", problem_id: 2 },
//   { kind: "block", area: { type: "grid", x_min: -10, x_max: 10, y_min: -10, y_max: 10, step: 1, show_axes: true } },
//   { kind: "page_break" },
//   { kind: "problem", problem_id: 3 },
// ];

// Output
//
// const groups: ItemGroup[] = [
//   // group 0: single
//   {
//     kind: "single",
//     item: { kind: "text", variant: "heading", markdown: "Warm-up" },
//   },

//   // group 1: flow
//   {
//     kind: "flow",
//     items: [
//       { kind: "problem", problem_id: 1 },
//       { kind: "problem", problem_id: 2 },
//       { kind: "block", area: { type: "grid", x_min: -10, x_max: 10, y_min: -10, y_max: 10, step: 1, show_axes: true } },
//     ],
//   },

//   // group 2: single
//   {
//     kind: "single",
//     item: { kind: "page_break" },
//   },

//   // group 3: flow
//   {
//     kind: "flow",
//     items: [
//       { kind: "problem", problem_id: 3 },
//     ],
//   },
// ];