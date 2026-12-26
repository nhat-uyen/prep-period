import type { Note } from "../types/lesson";

const LABEL: Record<Note["type"], string> = {
  text: "",
  definition: "**Definition:** ",
  formula: "**Formula:** ",
  important: "**Important:** ",
};
export function noteMarkdown(note: Note): string {
  return LABEL[note.type] + note.content;
}
export function notesMarkdown(notes: Note[], title?: string): string {
  const list = notes.map((note) => `- ${noteMarkdown(note)}`).join("\n");
  return title ? `**${title}**\n\n${list}` : list;
}