// Function that decides which PrintCopy to use based on the current audience and format

import type { Audience, PrintCopy, PrintSettings } from "../types/print";

export function settingsForCopy(settings: PrintSettings, audience: Audience, copy: PrintCopy): PrintSettings {
  if (audience === "student" || copy !== "key") {
    return { ...settings, show_answers: false, template: "worksheet" };
  }
  return { ...settings, show_answers: true, template: "answer_key" };
}
