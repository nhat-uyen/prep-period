import { expect, test } from "vitest";
import { DEFAULT_PRINT_SETTINGS } from "../components/print/printSettings";
import { splitWorksheet, toWorksheet } from "./worksheet";

test("packing and unpacking gives back what you started with", () => {
  const settings = { ...DEFAULT_PRINT_SETTINGS, columns: 2 as const };
  const layout = { items: [{ kind: "page_break" as const }] };

  expect(splitWorksheet(toWorksheet(settings, layout))).toEqual({ settings, layout });
});