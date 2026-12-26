import type { LessonDraft } from "../../types/lesson";
import { Card, CardContent, Chip, Stack, TextField, Typography } from "@mui/material";
import MathText from "../MathText";
import { SECTION_STYLE } from "../../utils/sectionStyles";
import { notesMarkdown } from "../../utils/noteMarkdown";

/**
 * Student version - Screen format
 */

type StudentLessonViewProps = {
  lesson: LessonDraft;
};

export default function StudentLessonView({ lesson }: StudentLessonViewProps) {
  return (
    <Card elevation={0} sx={{ mt: 3, border: "1px solid", borderColor: "divider" }}>
      <CardContent sx={{ p: { xs: 2, md: 4 } }}>
        <Stack spacing={1} sx={{ mb: 3 }}>
          <Typography variant="overline" color="primary.main" sx={{ fontWeight: 800, letterSpacing: ".12em" }}>
            Student version
          </Typography>
          <Typography variant="h2" sx={{ fontSize: { xs: "2rem", md: "2.8rem" } }}>
            {lesson.title}
          </Typography>
          <Typography color="text.secondary">
            Grade {lesson.grade} · {lesson.duration_minutes} minutes
          </Typography>
        </Stack>

        <Stack spacing={2.5}>
          {lesson.activities
            .filter((activity) => activity.name.trim() || activity.problem_sets.length > 0)
            .map((activity, activityIndex) => {
              const style = SECTION_STYLE[activity.section ?? "Default"];
              return (
                <Stack
                  key={`${activity.name}-${activityIndex}`}
                  className="lesson-activity"
                  spacing={2}
                  sx={{
                    p: 2,
                    borderRadius: 2,
                    backgroundColor: "rgba(31, 92, 85, .06)",
                    border: "1px solid",
                    borderColor: "rgba(31, 92, 85, .12)",
                    borderLeft: `6px solid ${style.color}`,
                  }}
                >
                  <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", gap: 2 }}>
                    <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
                      {activity.name}
                    </Typography>
                    <Chip
                      size="small"
                      label={`${activity.duration_minutes} min`}
                      color="primary"
                      variant="outlined"
                    />
                  </Stack>
                  <Stack spacing={2}>
                    {activity.problem_sets.filter((problemSet) => problemSet.problems.length > 0)
                      .map((problemSet, setIndex) => (
                        <Stack
                          key={`${problemSet.position}-${setIndex}`}
                          spacing={1.5}
                          sx={{
                            p: 2,
                            border: "1px solid",
                            borderColor: "divider",
                            borderRadius: 2,
                            backgroundColor: "background.paper",
                          }}
                        >
                          {problemSet.notes.length > 0 && (
                            <MathText>{notesMarkdown(problemSet.notes, "Notes:")}</MathText>
                          )}
                          <Typography variant="subtitle2" color="text.secondary"><MathText>{problemSet.question}</MathText></Typography>

                          {problemSet.problems.map((problem, problemIndex) => (
                            <Stack
                              key={`${problem.position}-${problemIndex}`}
                              spacing={1}
                              sx={{
                                p: 2,
                                borderRadius: 2,
                                border: "1px solid",
                                borderColor: "divider",
                                backgroundColor: "background.paper",
                              }}
                            >
                              <Typography>
                                {problem.position != null && <strong>{`${problem.position + 1})`} </strong>}
                                <MathText>{problem.problem}</MathText>
                              </Typography>

                              <TextField
                                label="Your work"
                                multiline
                                minRows={4}
                                placeholder="Show your work here..."
                                fullWidth
                              />
                            </Stack>
                          )
                          )}
                        </Stack>
                      ))}
                  </Stack>
                </Stack>
              );
            })}
        </Stack>
      </CardContent>
    </Card>
  );
}
