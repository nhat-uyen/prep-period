/**
 * LessonForm module
 *
 * Renders a form for collecting lesson generation parameters and submits
 * them to the lessons API. Calls `onLessonGenerated` with the created lesson
 * when the request succeeds.
 */
import { useRef, useState } from "react";
import { Button, Checkbox, FormControl, FormControlLabel, FormGroup, FormHelperText, FormLabel, LinearProgress, Paper, Radio, RadioGroup, Stack, TextField, Typography } from "@mui/material";

import { streamLesson } from "../../api/lessons";
import type { SectionKey, WordProblems, LessonDraft } from "../../types/lesson";
import { assignResponseArea } from "../../utils/assignResponseArea";
import { SECTION_KEYS, SECTION_OPTIONS, toggleAllSections, toggleSection, WORD_PROBLEMS_OPTIONS } from "../../utils/sectionsOptions";


type LessonFormProps = ({
  onLessonGenerated: (lessondraft: LessonDraft) => void;
  setError: (error: string) => void
});

export default function LessonForm({ setError, onLessonGenerated }: LessonFormProps) {
  const [topic, setTopic] = useState("");
  const [grade, setGrade] = useState("");
  const [duration, setDuration] = useState("");
  const [learningGoals, setLearningGoals] = useState([""]);
  const [sections, setSections] = useState<SectionKey[]>(SECTION_KEYS);
  const [wordProblems, setWordProblems] = useState<WordProblems>("none");

  const [learningGoalError, setLearningGoalError] = useState("");
  const [userMode, setUserMode] = useState<"blank" | "auto">("blank");

  const [isGenerating, setIsGenerating] = useState(false);
  const [receivedCharacters, setReceivedCharacters] = useState(0);
  const lessonFormRef = useRef<HTMLFormElement>(null);

  const allSelected = sections.length === SECTION_KEYS.length;
  const noneSelected = sections.length === 0;

  async function handleSubmit(e: { preventDefault: () => void; }) {
    e.preventDefault();
    setError("");
    const learningOutcomes = learningGoals.map((goal) => goal.trim()).filter(Boolean);
    if (learningOutcomes.length === 0) {
      setLearningGoalError("Enter at least one learning goal.");
      return;
    }
    setLearningGoalError("");
    setReceivedCharacters(0);
    setIsGenerating(true);

    try {
      const streamedLesson = await streamLesson(
        {
          topic,
          grade,
          duration_minutes: Number(duration),
          learning_outcomes: learningOutcomes,
          sections,
          word_problems: wordProblems,
        },
        chunk => setReceivedCharacters(previous => previous + chunk.length),
      );
      // the response_area is assigned right after lesson is done generated and before the lesson is passed to GenerateLesson Page
      onLessonGenerated(assignResponseArea(streamedLesson, userMode));

    } catch (error) {
      console.error(error);
      setError(
        error instanceof Error && error.message
          ? `Failed to generate lesson: ${error.message}`
          : "Failed to generate lesson. Please try again");
    } finally {
      setIsGenerating(false);
    }
  }

  return (
    <Paper ref={lessonFormRef} component="form" onSubmit={handleSubmit} elevation={0} sx={{ p: { xs: 2, md: 3 }, backgroundColor: "background.paper" }}>
      <Stack spacing={{ xs: 2.5, md: 3 }}>
        <Typography variant="h5">Set the lesson parameters</Typography>
        <TextField
          label="Topic"
          id="lesson-topic"
          name="topic"
          placeholder="e.g. Adding fractions"
          value={topic}
          onChange={e => setTopic(e.target.value)}
        />
        <Stack spacing={{ xs: 1, md: 2 }}>
          <Typography variant="subtitle1">Learning goals (at least 1, up to 5)</Typography>
          {learningGoals.map((goal, index) => (
            <Stack key={index} direction="row" spacing={1} sx={{ alignItems: "flex-start" }}>
              <TextField
                fullWidth
                label={`Learning goal ${index + 1}`}
                value={goal}
                error={Boolean(learningGoalError) && !goal.trim()}
                helperText={index === 0 ? learningGoalError : undefined}
                onChange={(event) => {
                  setLearningGoals(learningGoals.map((currentGoal, goalIndex) =>
                    goalIndex === index ? event.target.value : currentGoal
                  ));
                  if (event.target.value.trim()) setLearningGoalError("");
                }}
              />
              {learningGoals.length > 1 && (
                <Button
                  type="button"
                  color="error"
                  onClick={() => setLearningGoals(learningGoals.filter((_, goalIndex) => goalIndex !== index))}
                  sx={{ minWidth: "auto" }}
                  aria-label={`Remove learning goal ${index + 1}`}
                >
                  Remove
                </Button>
              )}
            </Stack>
          ))}
          <Button
            type="button"
            disabled={learningGoals.length >= 5}
            onClick={() => setLearningGoals([...learningGoals, ""])}
            sx={{ alignSelf: "flex-start" }}
          >
            Add learning goal
          </Button>
        </Stack>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={{ xs: 2, sm: 2 }}>
          <TextField
            fullWidth
            label="Grade"
            id="lesson-grade"
            name="grade"
            placeholder="e.g. 8, college level, or GED"
            value={grade}
            type="text"
            onChange={e => setGrade(e.target.value)}
          />
          <TextField
            fullWidth
            label="Period duration (mins)"
            id="lesson-duration"
            name="duration"
            value={duration}
            type="number"
            slotProps={{ htmlInput: { min: 1 } }}
            onChange={e => setDuration(e.target.value)}
          />

        </Stack>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={{ xs: 2, sm: 2 }}>
          <FormControl component="fieldset" error={noneSelected}>
            <FormLabel component="legend">Lesson sections</FormLabel>
            <FormGroup>
              <FormControlLabel
                label="All sections"
                control={
                  <Checkbox checked={allSelected}
                    indeterminate={!allSelected && !noneSelected}
                    onChange={() => setSections(toggleAllSections(sections))}
                  />
                }
              />
              {SECTION_OPTIONS.map(({ key, name }) => (
                <FormControlLabel
                  key={key}
                  label={name}
                  sx={{ ml: 2 }}
                  control={
                    <Checkbox
                      checked={sections.includes(key)}
                      onChange={() => setSections(toggleSection(sections, key))}
                    />
                  }
                />
              ))}
            </FormGroup>
            {noneSelected && (<FormHelperText error>Pick at least one section.</FormHelperText>)}
          </FormControl>
          <FormControl>
            <FormLabel id="word-problems-label">Problem types</FormLabel>
            <RadioGroup
              aria-labelledby="word-problems-label"
              value={wordProblems}
              onChange={(e) => setWordProblems(e.target.value as WordProblems)}
            >
              {WORD_PROBLEMS_OPTIONS.map(({ key, label }) => (
                <FormControlLabel
                  key={key}
                  value={key}
                  label={label}
                  control={<Radio />}
                />
              ))}
            </RadioGroup>
          </FormControl>
          {/* two options to choose for response_area: blank area or matching response_area with the problem */}
          <FormControl>
            <FormLabel id="response-area-label">Response area</FormLabel>
            <RadioGroup
              aria-labelledby="response-area-label"
              value={userMode}
              onChange={(e) => setUserMode(e.target.value as "blank" | "auto")}
            >
              <FormControlLabel
                value="blank"
                label="Leave workspace blank"
                control={<Radio />}
              />
              <FormControlLabel
                value="auto"
                label="Fill each problem's workspace with the appropriate response area"
                control={<Radio />}
              />
            </RadioGroup>
          </FormControl>
        </Stack>
        {isGenerating && (
          <Stack spacing={1} aria-live="polite">
            <Typography variant="body2" color="text.secondary">
              Generating lesson… {receivedCharacters.toLocaleString()} characters received
            </Typography>
            <LinearProgress />
          </Stack>
        )}
        <Button type="submit" variant="contained" size="large" disabled={isGenerating}>
          {isGenerating ? "Generating…" : "Generate Lesson"}
        </Button>
      </Stack>
    </Paper>
  );
}
