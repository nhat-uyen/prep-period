import type { ResponseArea } from "../types/lesson";
import { RESPONSE_AREA_DEFAULTS } from "./responseAreaDefaults";

export function resolveArea(
  itemArea?: ResponseArea | null,
  setArea?: ResponseArea | null,
): ResponseArea {
  return itemArea ?? setArea ?? RESPONSE_AREA_DEFAULTS.blank;
}