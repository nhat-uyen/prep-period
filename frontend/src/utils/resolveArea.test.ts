// utils/resolveArea.test.ts
import { expect, test } from "vitest";
import { resolveArea } from "./resolveArea";
import { RESPONSE_AREA_DEFAULTS } from "./responseAreaDefaults";

const grid = { ...RESPONSE_AREA_DEFAULTS.grid } as const;   // adjust to your real shape
const lines = { ...RESPONSE_AREA_DEFAULTS.lines } as const;

test("the item's own area wins", () => {
  return expect(resolveArea(grid, lines)).toEqual(grid);
});

test("falls back to the set's area", () => {
  expect(resolveArea(null, lines)).toEqual(lines);
});

test("falls back to blank when neither has one", () => {
  expect(resolveArea(undefined, null)).toEqual(RESPONSE_AREA_DEFAULTS.blank);
});