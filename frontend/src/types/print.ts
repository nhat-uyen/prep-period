import type { ResponseArea } from "./lesson";

export type Audience = "teacher" | "student";
export type Format = "screen" | "print";
export type PrintCopy = "plan" | "work" | "key"

// ---------------------Types for print settings------------------------

export type PrintTemplate = "worksheet" | "answer_key"

export interface PrintSettings {
  template: PrintTemplate;
  font_size: "small" | "medium" | "large";
  spacing: "compact" | "normal" | "roomy";
  columns: 1 | 2;
  show_answers: boolean;
  header: { name: boolean; date: boolean; period: boolean };
  paper: "letter" | "a4";
}

// ----------------Types for worksheet layout-----------------------

// default = blank under all problems; custom = uses the response_area specified for each problem, or the default if none is specified
export type WorksheetItem =
  | { kind: "problem"; problem_uid: string; response_area?: ResponseArea }
  | { kind: "block"; area: ResponseArea; caption?: string }
  | { kind: "text"; variant: "heading" | "body"; markdown: string }
  | { kind: "page_break" };

export interface WorksheetLayout {
  items: WorksheetItem[];
};

// -------Combine the settings and layout into a single type for the worksheet----------
export interface Worksheet extends PrintSettings {
  layout?: WorksheetLayout | null;
}


// ------- Example of a worksheet object ---------
// {
//   "template": "worksheet",
//   "font_size": "medium",
//   "spacing": "normal",
//   "columns": 1,
//   "show_answers": false,
//   "header": { "name": true, "date": true, "period": false },
//   "paper": "letter",
//   "layout": {
//     "items": [
//       { "kind": "text", "variant": "heading", "markdown": "Warm up" },
//       { "kind": "text", "variant": "body",
//         "markdown": "**Solve for $y$ in each equation.** Use inverse operations to isolate $y$." },
//       { "kind": "problem", "problem_id": "3f9c1b7a2e4d4f0b8a6c5d1e9b7a2c40" },
//       { "kind": "problem", "problem_id": "b81d5e0c7a3f4e29a1d6c4f8e2b09a37" },
//       { "kind": "page_break" },
//       { "kind": "text", "variant": "heading", "markdown": "Independent Practice" },
//       { "kind": "problem", "problem_id": "5ac2e8f1d03b4c76b9e1a7d4f6c28e15",
//         "response_area": { "type": "grid", "x_min": -10, "x_max": 10, "y_min": -10, "y_max": 10, "step": 1, "show_axes": true } },
//       { "kind": "block", "area": { "type": "blank", "height": "large" }, "caption": "Extra workspace" }
//     ]
//   }
// }