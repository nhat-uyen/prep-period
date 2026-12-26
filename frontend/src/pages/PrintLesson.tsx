import { useEffect, useMemo, useState } from "react";
import { useParams, useSearchParams } from "react-router";
import { getLessonByID } from "../api/lessons";
import PrintGlobalStyles from "../components/print/PrintGlobalStyles";
import type { Lesson } from "../types/lesson";
import { decodePrintSettings } from "../components/print/printSettings";
import type { Audience, PrintCopy, Worksheet } from "../types/print";
import { getWorksheet } from "../api/worksheet";
import { settingsForCopy } from "../utils/printCopy";
import PrintTeacherView from "../components/print/PrintTeacherView";
import PrintStudentView from "../components/print/PrintStudentView";

// This page is only for after a lesson has been generated and saved, and the user wants to print it. 
// This page is NOT ACCESSIBLE from the main navigation
// only accessible via a link from the GenerateLesson page.

export default function PrintLesson() {
  const { id } = useParams();
  const [searchParams] = useSearchParams();

  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [worksheet, setWorksheet] = useState<Worksheet | null>(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // for determining the audience and copy type from the URL search parameters
  const audience: Audience = searchParams.get("audience") === "teacher" ? "teacher" : "student";
  const copyParam = searchParams.get("copy");
  const copy = copyParam === "work" || copyParam === "key" ? copyParam : "plan";
  const copyForSettings: PrintCopy = copy === "plan" ? "work" : "key";

  // for printing
  const settingsParam = searchParams.get("settings");
  const settings = useMemo(() => {
    if (settingsParam) return decodePrintSettings(settingsParam);
    return decodePrintSettings(null);
  }, [settingsParam]);

  // Decide whether answer key should be shown based on the audience and copy type
  const mainSettings = useMemo(
    () => settingsForCopy(settings, audience, copyForSettings),
    [settings, audience, copyForSettings]
  );

  useEffect(() => {
    const lessonId = Number(id);
    let cancelled = false;

    Promise.all([getLessonByID(lessonId), getWorksheet(lessonId)]).then(([loadedLesson, loadedWorksheet]) => {
      if (cancelled) return;
      setLesson(loadedLesson);
      setWorksheet(loadedWorksheet);
    })
      .catch(() => {
        if (!cancelled) setError("Could not load this lesson.");
      });
    return () => { cancelled = true };
  }, [id]);

  // Wait for fonts to be ready before rendering the print view
  useEffect(() => {
    if (!lesson) return;
    let cancelled = false;
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => requestAnimationFrame(() => {
        if (!cancelled) setReady(true);
      })
      );
    });
    return () => { cancelled = true; };
  }, [lesson]);

  return (
    <div data-print-ready={ready ? "true" : "false"}
      data-print-error={error ? "true" : "false"}>
      {error && <p>Error: {error}</p>}
      <PrintGlobalStyles paper={mainSettings.paper} />
      {lesson && (
        audience === "teacher" && (copy === "plan" || copy === "work")
          // settings = printer settings that will be sent through the URL
          ? <PrintTeacherView lesson={lesson} settings={mainSettings} />
          : <PrintStudentView lesson={lesson} settings={mainSettings} layout={worksheet?.layout} />)}
    </div>
  );
}
