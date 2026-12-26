import { useEffect, useState } from "react";
import { getLessons, deleteLesson, getLessonByID, clearLessons } from "../api/lessons";
import { type Lesson } from "../types/lesson";
import LessonHistory from "../components/LessonHistory";
import { Link } from "react-router";
import { Alert, Box, Button, Container, Divider, Paper, Stack, Typography } from "@mui/material";
import TeacherLessonView from "../components/view/TeacherLessonView";
import { ArrowBack } from "@mui/icons-material";

// need to add Props when passing constant from one component to another
type HistoryProps = {
  history: Lesson[];
  setHistory: (lessons: Lesson[]) => void;
  removeLesson: (lessonId: number) => void;
  clearHistory: () => void;
}

function History({ history, setHistory, removeLesson, clearHistory }: HistoryProps) {
  const [error, setError] = useState('');
  const [lesson, setLesson] = useState<Lesson | null>(null);

  useEffect(() => {
    async function loadHistory() {
      try {
        const result = await getLessons();
        setHistory(result);
      } catch (error) {
        console.error("Failed to load history", error);
        setError("Failed to load history.");
      }
    }
    loadHistory();
  }, [setHistory]);

  async function handleLessonSelected(lessonId: number) {
    try {
      setError("")

      if (lesson?.id !== lessonId) {
        const selectedLesson = await getLessonByID(lessonId);
        setLesson(selectedLesson);
      }
    } catch (error) {
      console.error(error);
      setError("Failed to load lesson")
    }
  }

  async function handleLessonDeleted(lessonId: number) {
    try {
      setError("");
      await deleteLesson(lessonId);
      removeLesson(lessonId)
      if (lesson?.id === lessonId) {
        setLesson(null)
      }
    } catch (error) {
      console.error(error);
      setError("Failed to delete lesson.")
    }
  }

  async function handleClearHistory() {
    try {
      setError("");
      await clearLessons();
      clearHistory();
      setLesson(null);
    } catch (error) {
      console.error("Failed to clear history:", error);
      setError("Failed to clear lesson history.");
    }
  }

  return (
    <Box component="main" sx={{ py: { xs: 4, md: 7 } }}>
      <Container maxWidth="lg">
        <Stack spacing={1} sx={{ mb: 4 }}>
          <Button component={Link} to="/" variant="outlined" color="primary" startIcon={<ArrowBack />} sx={{ alignSelf: "flex-start" }}>
            Back to Home
          </Button>
          <Typography variant="overline" color="primary.main" sx={{ fontWeight: 800, letterSpacing: ".14em" }}>Your workspace</Typography>
          <Typography variant="h1" sx={{ fontSize: { xs: "2.6rem", md: "4rem" } }}>History</Typography>
          <Typography color="text.secondary">Return to a saved lesson and review the plan.</Typography>
        </Stack>
        {history.length === 0
          ? <Paper elevation={0} sx={{ p: { xs: 3, md: 5 }, textAlign: "center" }}>
            <Typography variant="h5" sx={{ mb: 1 }}>No past lessons yet</Typography>
            <Typography color="text.secondary" sx={{ mb: 3 }}>Generate your first lesson to start building a useful teaching archive.</Typography>
            <Button component={Link} to="/generate" variant="contained">Generate a lesson</Button>
          </Paper>
          : <>
            {error && <Alert severity="error" sx={{ mb: 3 }}>{error}</Alert>}
            <Paper elevation={0} sx={{ p: 2.5 }}>
              <Typography variant="h5" sx={{ mb: 2 }}>Saved Lessons</Typography>
              <LessonHistory
                lessons={history}
                onLessonSelected={handleLessonSelected}
                onLessonDeleted={handleLessonDeleted}
              />
            </Paper>
            <Button color="error" variant="outlined" onClick={handleClearHistory} sx={{ mt: 3 }}>
              Delete All Lessons
            </Button>
          </>}
        {lesson !== null
          ? <Box sx={{ mt: 4 }}>
            <TeacherLessonView lesson={lesson} />
          </Box>
          : null}
        <Divider sx={{ mt: 5 }} />
      </Container>
    </Box>
  )
}

export default History;