import { describe, expect, it } from "vitest";
import { mergeSx } from "./mergeSx";

describe("mergeSx", () => {
  it("returns just the default when no extra is provided", () => {
    const base = { color: "red" };
    expect(mergeSx(base)).toEqual([base]);
  });

  it("places extra on top of the default when a single extra is provided", () => {
    const base = { color: "red" };
    const extra = { color: "blue" };
    expect(mergeSx(base, extra)).toEqual([base, extra]);
  });

  it("places all extras on top of the default when an array of extras is provided", () => {
    const base = { color: "red", fontSize: "12px" };
    const extra1 = { color: "green" };
    const extra2 = { fontsize: "10px" };
    expect(mergeSx(base, [extra1, extra2])).toEqual([base, extra1, extra2]);
  });
});