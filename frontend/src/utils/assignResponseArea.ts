import type { LessonDraft, ProblemSet, ResponseArea } from "../types/lesson"
import { RESPONSE_AREA_DEFAULTS } from "./responseAreaDefaults";

const NUMBER_LINE_WORDS = ["number line",]
const GRID_WORDS = ["graph", "plot", "coordinate", "axis"]

export default function pickResponseArea(problemSet: ProblemSet): ResponseArea {
  const text = `${problemSet.question} ${problemSet.instructions}`.toLowerCase();
  if (NUMBER_LINE_WORDS.some(word => text.includes(word))) {
    return { ...RESPONSE_AREA_DEFAULTS.number_line }
  }
  if (GRID_WORDS.some(word => text.includes(word))) {
    return { ...RESPONSE_AREA_DEFAULTS.grid };
  }
  return { ...RESPONSE_AREA_DEFAULTS.blank };

}

export function assignResponseArea(lesson: LessonDraft, mode: "auto" | "blank"): LessonDraft {
  return {
    ...lesson,
    activities: lesson.activities.map((activity) => ({
      ...activity,
      problem_sets: activity.problem_sets.map((problemSet) => ({
        ...problemSet, response_area: problemSet.response_area ??
          (mode === "auto" ? pickResponseArea(problemSet) : { ...RESPONSE_AREA_DEFAULTS.blank }),
      })),
    })),
  };
}
