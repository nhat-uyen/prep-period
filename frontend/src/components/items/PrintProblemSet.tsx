import type { Theme } from "@emotion/react";
import type { ProblemSet, ResponseArea } from "../../types/lesson";
import { Box, type SxProps } from "@mui/material";
import { printSx } from "../print/printStyles";
import { ProblemSetInstructions, ProblemSetNotes, ProblemSetQuestion } from "./problemParts";
import { mergeSx } from "../../utils/mergeSx";
import { RESPONSE_AREA_DEFAULTS } from "../../utils/responseAreaDefaults";
import PrintProblem from "./PrintProblem";

interface PrintProblemSetProps {
  problemSet: ProblemSet;
  area?: ResponseArea | null;
  showArea?: boolean;
  showAnswer?: boolean;
  showExplanation?: boolean;
  sx?: SxProps<Theme>;
  questionSx?: SxProps<Theme>;
  answerSx?: SxProps<Theme>;
}

export default function PrintProblemSet({
  problemSet, area, showArea, showAnswer, showExplanation, sx, questionSx, answerSx
}: PrintProblemSetProps) {
  // 
  const shownArea = area ?? problemSet.response_area ?? RESPONSE_AREA_DEFAULTS.blank;

  return (
    <Box sx={mergeSx(printSx.problem, sx)}>
      <Box sx={printSx.problemRow}>
        <Box>
          <ProblemSetQuestion sx={questionSx}>{problemSet.question}</ProblemSetQuestion>
          <ProblemSetInstructions>{problemSet.instructions}</ProblemSetInstructions>
          <ProblemSetNotes notes={problemSet.notes} />
        </Box>
      </Box>
      {problemSet.problems.map((problem, problemIndex) => (
        <Box key={problem.id ?? problemIndex} sx={printSx.problemRow}>
          <PrintProblem
            key={problem.id ?? problemIndex}
            problem={problem}
            showArea={showArea}
            area={shownArea}
            answerSx={answerSx}
            showAnswer={showAnswer}
            showExplanation={showExplanation}
          />
        </Box>
      ))}
    </Box>
  );
}