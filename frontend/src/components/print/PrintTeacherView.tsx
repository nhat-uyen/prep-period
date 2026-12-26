import { Box, Typography } from "@mui/material";
import type { LessonDraft } from "../../types/lesson";
import type { PrintCopy, PrintSettings } from "../../types/print";
import { printSx } from "./printStyles";
import PrintPage from "./PrintPage";
import { DEFAULT_PRINT_SETTINGS } from "./printSettings";
import PrintList from "../items/PrintList";
import { mergeSx } from "../../utils/mergeSx";
import PrintMath from "../items/PrintMath";
import PrintText from "../items/PrintText";
import NoteLines from "../items/NoteLines";
import PrintLabel from "../items/PrintLabel";
import PrintProblemSet from "../items/PrintProblemSet";

// This is the view of the Print version => needs to look like the actual Print paper

interface Props {
  lesson: LessonDraft;
  settings: PrintSettings;
  copy?: PrintCopy;
}

const NOTE_LINES = 3;

export default function PrintTeacherView({ lesson, settings = DEFAULT_PRINT_SETTINGS, copy }: Props) {
  return (
    <PrintPage
      settings={settings}
      title={lesson.title}
      tag="Teacher plan"
      subtitle={`Grade ${lesson.grade} - ${lesson.duration_minutes} minutes`}
    >
      <PrintList label="Objectives" items={lesson.objectives} />
      <PrintList label="Prior Knowledge" items={lesson.prior_knowledge} />
      <PrintList label="Materials" items={lesson.materials} />

      {lesson.activities.map((activity, activityIndex) => (
        <Box key={activityIndex} sx={printSx.planActivity}>
          <Typography variant="h6" component="h2" sx={mergeSx(printSx.activityTitle, { mt: 3 })}>
            <PrintMath component="span">{activity.name}</PrintMath>{" "}
            <PrintText>({activity.duration_minutes} minutes)</PrintText>
          </Typography>

          <PrintList label="Teacher actions" items={activity.teacher_actions} />
          <PrintList label="Questions to ask" items={activity.teacher_prompts} />
          <PrintList label="Look-fors" items={activity.look_fors} />

          {activity.problem_sets.length > 0 && <PrintLabel>Problems</PrintLabel>}
          {activity.problem_sets.map((problemSet, setIndex) => (
            <PrintProblemSet
              key={setIndex}
              problemSet={problemSet}
              area={problemSet.response_area}
              showArea={copy === "work"}
              showAnswer={copy === "plan"}
              showExplanation={copy === "plan"}
            />
          ))}

          {activity.teacher_notes_prompts.filter((prompt) => prompt.trim()).map((prompt, index) => (
            <NoteLines key={index} lines={NOTE_LINES} prompt={prompt} />
          ))}
        </Box>
      ))}
    </PrintPage>
  );
}