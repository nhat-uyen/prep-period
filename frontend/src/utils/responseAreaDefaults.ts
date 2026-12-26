import type { ResponseArea } from "../types/lesson";

// One default per response area kind.
// IMPORTANT: when you give one of these to a problem, give a COPY
// (for example { ...RESPONSE_AREA_DEFAULTS.grid }), never the original.
// Otherwise every problem shares the same object, and editing one changes them all.
export const RESPONSE_AREA_DEFAULTS = {
  blank: { type: "blank", height: "small" },
  lines: { type: "lines", count: 4 },
  grid: {
    type: "grid",
    x_min: -10,
    x_max: 10,
    y_min: -10,
    y_max: 10,
    step: 1,
    show_axes: true,
  },
  number_line: { type: "number_line", min: -10, max: 10, step: 1 },
} satisfies Record<string, ResponseArea>;