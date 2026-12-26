import { Link } from 'react-router';
import { useEffect, useMemo, useRef, useState } from 'react';
import { ArrowBack, Print } from '@mui/icons-material';
import { Alert, Box, Button, Container, Stack, Typography } from '@mui/material';


import LessonForm from '../components/create/LessonForm';
import LessonEditor from '../components/edit/LessonEditor';
import type { Lesson, LessonDraft } from '../types/lesson';
import { saveLesson, updateLesson } from '../api/lessons';
import TeacherLessonView from '../components/view/TeacherLessonView';
import StudentLessonView from '../components/view/StudentLessonView';
import { backButtonSx, headingSx, lessonFormSx, pageSx, pageTitleSx, savedLessonActionsSx, savedLessonAlertSx, unsavedLessonActionsSx, } from './GenerateLesson.styles';
import { decodePrintSettings } from '../components/print/printSettings';
import LessonViewBar from '../components/LessonViewBar';
import type { Audience, Format, PrintCopy } from '../types/print';
import PrintTeacherView from '../components/print/PrintTeacherView';
import PrintGlobalStyles from '../components/print/PrintGlobalStyles';
import { settingsForCopy } from '../utils/printCopy';
import PrintStudentView from '../components/print/PrintStudentView';

// Notes for later: put all styling in GenerateLesson.styles.ts, and use sx prop to apply styles. 

type GenerateProps = {
  addLesson: (lesson: Lesson) => void;
  editLesson: (lesson: Lesson) => void;
}

export default function GenerateLesson({ addLesson, editLesson }: GenerateProps) {
  const [displayLesson, setDisplayLesson] = useState<LessonDraft | null>(null);
  const [savedLesson, setSavedLesson] = useState<Lesson | null>(null);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  const [format, setFormat] = useState<Format>("screen");
  const [audience, setAudience] = useState<Audience>("teacher");
  const [copy, setCopy] = useState<PrintCopy>("plan");

  //  Move user's view to the lesson form when the page loads
  const lessonFormRef = useRef<HTMLDivElement>(null);
  const lessonActionsRef = useRef<HTMLDivElement>(null);

  // Print settings
  const previewSettings = useMemo(() => decodePrintSettings(null), []);
  const mainSettings = useMemo(
    () => settingsForCopy(previewSettings, audience, copy),
    [previewSettings, audience, copy]
  );

  useEffect(() => {
    if (!savedLesson) return;
    lessonActionsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [savedLesson]);

  function handleLessonGenerated(newLesson: LessonDraft) {
    setError("");
    setDisplayLesson(newLesson);
    setSavedLesson(null);
    setEditing(false);
  }

  async function handleLessonSaved() {
    if (!displayLesson || isSaving) return;

    try {
      setError("");
      setIsSaving(true);
      const saved = await saveLesson(displayLesson);
      setSavedLesson(saved);
      setDisplayLesson(saved);
      addLesson(saved);
    } catch (saveError) {
      console.error("Failed to save lesson:", saveError);
      setError("Could not save the lesson. Please try again.");
    } finally {
      setIsSaving(false);
    }
  }

  function handleGenerateAgain() {
    setDisplayLesson(null);
    setSavedLesson(null);
    setEditing(false);
    setCopy("work");
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }


  async function handleLessonUpdated(updatedLesson: Lesson) {
    try {
      setError("");
      const savedUpdatedLesson = await updateLesson(updatedLesson.id, updatedLesson);
      editLesson(savedUpdatedLesson);
      setSavedLesson(savedUpdatedLesson);
      setDisplayLesson(savedUpdatedLesson);

      setEditing(false);
    } catch (error) {
      console.error("Failed to update lesson:", error);
      setError("Failed to save lesson.")
    }
  }

  return (
    <Box component="main" sx={pageSx}>
      <Container maxWidth="xl">
        <Stack spacing={1} sx={headingSx}>
          <Button
            component={Link}
            to="/"
            variant="outlined"
            color="primary"
            startIcon={<ArrowBack />}
            sx={backButtonSx}
          >
            Back to Home
          </Button>
          <Typography variant="overline" color="primary.main" sx={{ fontWeight: 800, letterSpacing: ".14em" }}>Lesson studio</Typography>
          <Typography variant="h1" sx={pageTitleSx}>Generate Lesson</Typography>
          <Typography color="text.secondary">Start with the shape of your class, then refine the plan once it is ready.</Typography>
        </Stack>
        <Box ref={lessonFormRef} sx={lessonFormSx(Boolean(displayLesson))}>
          <LessonForm onLessonGenerated={handleLessonGenerated} setError={setError} />
        </Box>
        {error && <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>}
        {savedLesson && editing && (
          <LessonEditor
            lesson={savedLesson}
            onSaved={handleLessonUpdated}
            onCancel={() => setEditing(false)}
          />
        )}

        {displayLesson && !editing && (
          <>
            {savedLesson && (
              <Stack
                ref={lessonActionsRef}
                direction={{ xs: "column", sm: "row" }}
                spacing={2}
                sx={savedLessonActionsSx}
              >
                <Alert severity="success" sx={savedLessonAlertSx}>
                  Lesson saved. You can now edit it.
                </Alert>
                <Button variant="contained" onClick={() => setEditing(true)}>
                  Edit Lesson
                </Button>
              </Stack>
            )}
            <LessonViewBar
              audience={audience}
              format={format}
              copy={copy}
              onAudienceChange={setAudience}
              onFormatChange={setFormat}
              onCopyChange={setCopy}
            />
            {format === "screen" && (
              <Box>
                {audience === "teacher" && <TeacherLessonView lesson={displayLesson} />}
                {audience === "student" && <StudentLessonView lesson={displayLesson} />}
              </Box>
            )}
            {format === "print" && (
              <Box>
                {savedLesson && (
                  <Button
                    component={Link}
                    // if the audience is teacher, a copy is specified. Student has one print version 
                    to={`/print/lessons/${savedLesson.id}?audience=${audience}${audience === "teacher" ? `&copy=${copy}` : ""}`}
                    target="_blank"
                    rel="noopener"
                    variant="outlined"
                    startIcon={<Print />}
                    sx={{ mb: 2 }}
                  >
                    Open in a new tab to print
                  </Button>
                )}
                <PrintGlobalStyles paper={mainSettings.paper} />
                {audience === "teacher" && (copy === "work" || copy === "plan")
                  ? <PrintTeacherView lesson={displayLesson} settings={mainSettings} copy={copy} />
                  : <PrintStudentView lesson={displayLesson} settings={mainSettings} />
                }
              </Box>
            )}
            <Stack direction="row" spacing={2} sx={unsavedLessonActionsSx}>
              <Button type="button" variant="contained" onClick={handleLessonSaved} disabled={isSaving}>
                {isSaving ? "Saving…" : "Save to database"}
              </Button>
              <Button type="button" onClick={handleGenerateAgain} disabled={isSaving}>
                Change inputs and generate again
              </Button>
            </Stack>
          </>
        )}
      </Container>
    </Box >
  )
}
