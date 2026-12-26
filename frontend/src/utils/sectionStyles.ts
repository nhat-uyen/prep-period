import type { SectionKey } from "../types/lesson";

export const SECTION_STYLE: Record<SectionKey | "Default", { label: string; color: string }> = {
  warm_up: { label: "Warm-up", color: "#c77d0a" },
  guided_practice: { label: "Guided practice", color: "#1f5c55" },
  independent_practice: { label: "Independent practice", color: "#3b5ba9" },
  Default: { label: "Activity", color: "#6b7280" },
}