import axios from "axios";
import type { PrintSettings, Worksheet, WorksheetLayout } from "../types/print";
import api from "./lessons";
import { DEFAULT_PRINT_SETTINGS } from "../components/print/printSettings";

export async function getWorksheet(lessonId: number): Promise<Worksheet | null> {
  try {
    const response = await api.get<Worksheet | null>(`/lessons/${lessonId}/worksheet`);
    return response.data ?? null
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function saveWorksheet(lessonId: number, worksheet: Worksheet): Promise<Worksheet> {
  const response = await api.put<Worksheet>(`/lessons/${lessonId}/workshet`, worksheet);
  return response.data
}

export async function deleteWorksheet(lessonId: number): Promise<void> {
  await api.delete(`/lessons/${lessonId}/worksheet`);
}

export function toWorksheet(settings: PrintSettings, layout?: WorksheetLayout | null): Worksheet {
  return { ...settings, layout: layout ?? null };
}

export function splitWorksheet(worksheet?: Worksheet | null): {
  settings: PrintSettings;
  layout: WorksheetLayout | undefined;
} {
  if (!worksheet) return { settings: DEFAULT_PRINT_SETTINGS, layout: undefined };
  const { layout, ...saved } = worksheet;
  return { settings: { ...DEFAULT_PRINT_SETTINGS, ...saved }, layout: layout ?? undefined };
}
