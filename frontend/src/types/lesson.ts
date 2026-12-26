import type { Worksheet } from "./print";

export type ResponseArea =
  | { type: "none" }
  | { type: "blank"; height: "small" | "medium" | "large" }
  | { type: "lines"; count: number }
  | {
    type: "grid";
    x_min: number;
    x_max: number;
    y_min: number;
    y_max: number;
    step: number;
    show_axes: boolean;
  }
  | { type: "number_line"; min: number; max: number; step: number }
  | { type: "table"; columns: string[]; rows: number; prefilled?: string[][] }
  | { type: "multiple_choice"; choices: string[]; layout?: "list" | "two_column" };


export type Problem = {
  uid: string;
  id?: number;
  problem_set_id?: number;
  position?: number | null;

  problem: string;
  solution: string;
  explanation?: string | null;

};

export type ProblemInput = Omit<Problem, "id" | "problem_set_id">;

export type NoteType = "text" | "definition" | "formula" | "important";
export interface Note { type: NoteType; content: string; };


export type ProblemSet = {
  id?: number;
  lesson_id?: number | null;
  activity_id?: number | null;
  position?: number | null;

  problem_type?: string | null;
  question: string;
  instructions: string;
  notes: Note[];
  problems: Problem[];
  skills: string[];
  difficulty?: string | null;
  response_area?: ResponseArea | null;
}


export type Activity = {
  id?: number;
  lesson_id?: number | null;
  position?: number | null;

  section: SectionKey | "Default";
  name: string;
  duration_minutes: number;

  teacher_actions: string[];
  teacher_prompts: string[];
  look_fors: string[];
  teacher_notes_prompts: string[];

  problem_sets: ProblemSet[];
};

// lesson type once saved in database; Usage: retrieved from the database
export type Lesson = {
  id: number;
  topic: string;
  grade: string;
  duration_minutes: number;
  title: string;
  objectives: string[];
  prior_knowledge: string[];
  materials: string[];
  activities: Activity[];
  worksheet?: Worksheet | null;
};

// lesson type when first created (before saving)
export type LessonDraft = Omit<Lesson, "id">;

export type WordProblems = "none" | "included" | "only";
export type SectionKey = "warm_up" | "guided_practice" | "independent_practice";

export type LessonRequest = {
  topic: string;
  grade: string;
  duration_minutes: number;
  learning_outcomes: string[];
  sections?: SectionKey[];
  word_problems?: WordProblems;
}

type LessonJson = Omit<LessonDraft, "topic" | "grade" | "duration_minutes">;

export type LessonSaveRequest = {
  topic: string;
  grade: string;
  duration_minutes: number;
  lesson: LessonJson;
}


export type Skill = {
  id: number;
  name: string;
  normalized_name: string;
};

export type Page<T> = {
  items: T[];
  limit: number;
  offset: number;
  has_more: boolean;
}


