import type { SectionKey, WordProblems } from "../types/lesson";

export const SECTION_OPTIONS: { key: SectionKey; name: string }[] = [
  { key: "warm_up", name: "Warm-up" },
  { key: "guided_practice", name: "Guided Practice" },
  { key: "independent_practice", name: "Independent Practice" },
];

export const WORD_PROBLEMS_OPTIONS: { key: WordProblems, label: string }[] = [
  { key: "none", label: "Concept problems" },
  { key: "included", label: "Concept problems + word problems" },
  { key: "only", label: "Word problems only" },
];

// build a list of only keys of SectionKey
export const SECTION_KEYS: SectionKey[] = SECTION_OPTIONS.map(o => o.key)

// Click one checkbox: add or remove it, and keey the lesson order
export function toggleSection(current: SectionKey[], key: SectionKey): SectionKey[] {
  const next = current.includes(key)
    ? current.filter(k => k !== key)    // toggle OFF: remove a previously toggle ON option
    : [...current, key];                // toggle ON: toggle ON on a new option
  return SECTION_KEYS.filter(k => next.includes(k));
}

// Click "All"  ---- ON: toggle ON all options ;  OFF: toggle OFF all options
export function toggleAllSections(current: SectionKey[]): SectionKey[] {
  return (
    current.length === SECTION_KEYS.length
      ? []
      : [...SECTION_KEYS]
  );
}