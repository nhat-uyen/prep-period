/**
 * Teacher version - Screen format
 *
 * Displays the teacher-facing lesson plan with objectives, materials,
 * activity guidance, and answer keys.
 */
import type { LessonDraft } from "../../types/lesson";
import { Card, CardContent, Chip, Divider, Grid, List, ListItem, ListItemText, Stack, Typography, } from "@mui/material";
import MathText from "../MathText";
import { SECTION_STYLE } from "../../utils/sectionStyles";
import { notesMarkdown } from "../../utils/noteMarkdown";

// To display list of items of teacher actions, questions to ask, and look-fors
function BulletList({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <Stack spacing={1}>
      <Typography variant="subtitle2" color="text.secondary">{title}</Typography>
      <ul style={{ margin: 0, paddingLeft: 20 }}>
        {items.map((item, index) => (
          <li key={`${item}-${index}`}><MathText>{item}</MathText></li>
        ))}
      </ul>
    </Stack>
  );
}


type TeacherLessonViewProps = {
  lesson: LessonDraft;
};

export default function TeacherLessonView({ lesson }: TeacherLessonViewProps) {
  return (
    <Card elevation={0} sx={{ mt: 3, border: "1px solid", borderColor: "divider" }}>
      <CardContent sx={{ p: { xs: 2, md: 4 } }}>
        <Stack spacing={1} sx={{ mb: 3 }}>
          <Typography variant="overline" color="primary.main" sx={{ fontWeight: 800, letterSpacing: ".12em" }}>
            Teacher version
          </Typography>
          <Typography variant="h2" sx={{ fontSize: { xs: "2rem", md: "2.8rem" } }}>
            {lesson.title}
          </Typography>
          <Typography color="text.secondary">
            Grade {lesson.grade} · {lesson.duration_minutes} minutes
          </Typography>
        </Stack>

        <Grid container spacing={3} sx={{ mb: 3 }}>
          {[
            { heading: "Objectives", items: lesson.objectives },
            { heading: "Prior Knowledge", items: lesson.prior_knowledge },
            { heading: "Materials", items: lesson.materials },
          ].map(({ heading, items }) => (
            <Grid key={heading} size={{ xs: 12, md: 4 }}>
              <Typography variant="h6" sx={{ mb: 1 }}>{heading}</Typography>
              <List dense disablePadding>
                {items.filter((item) => item.trim()).map((item) => (
                  <ListItem key={item} disableGutters>
                    <ListItemText primary={<Typography color="text.secondary">{item}</Typography>} />
                  </ListItem>
                ))}
              </List>
            </Grid>
          ))}
        </Grid>

        <Divider sx={{ mb: 3 }} />

        {/*--------------------------------------- Activities section -----------------------------------------*/}

        <Typography variant="h6" sx={{ mb: 2 }}>Activities</Typography>
        <Stack spacing={2}>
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
                    <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
                      <Chip size="small" label={style.label} sx={{ backgroundColor: style.color, color: "white" }} />
                      <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>{activity.name}</Typography>
                      <Chip size="small" label={`${activity.duration_minutes} min`} color="primary" variant="outlined" />
                    </Stack>

                    <BulletList title="Teacher actions" items={activity.teacher_actions} />
                    <BulletList title="Questions to ask" items={activity.teacher_prompts} />
                    <BulletList title="Look-fors" items={activity.look_fors} />
                    <BulletList title="Notes to jot down" items={activity.teacher_notes_prompts} />
                  </Stack>

                  {/* -------------------------------------------Problem sets section --------------------------------------*/}

                  <Stack spacing={1.5}>
                    {activity.problem_sets.filter((problemSet) => problemSet.problems.length > 0)
                      .map((problemSet, setIndex) => (
                        <Stack
                          key={problemSet.position ?? `${setIndex}`}
                          spacing={1}
                          sx={{
                            p: 2,
                            borderRadius: 2,
                            border: "1px solid",
                            borderColor: "divider",
                            backgroundColor: "background.paper",
                          }}
                        >
                          {problemSet.notes.length > 0 && (
                            <MathText>{notesMarkdown(problemSet.notes, "Notes:")}</MathText>
                          )}
                          <Typography>
                            <strong>Question:</strong> <MathText>{problemSet.question}</MathText>
                          </Typography>
                          <Typography><strong>Instruction:</strong> <MathText>{problemSet.instructions}</MathText></Typography>
                          <Typography><strong>Skills:</strong> {problemSet.skills.join(", ") || "—"}</Typography>
                          <Typography><strong>Difficulty:</strong> {problemSet.difficulty || "—"}</Typography>
                          <Stack spacing={1}>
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
                                <Typography>
                                  <strong>Answer:</strong> <MathText>{problem.solution}</MathText>
                                </Typography>
                                {problem.explanation && (
                                  <Typography>
                                    <strong>Explanation:</strong> <MathText>{problem.explanation}</MathText>
                                  </Typography>
                                )}
                              </Stack>
                            ))}
                          </Stack>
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
