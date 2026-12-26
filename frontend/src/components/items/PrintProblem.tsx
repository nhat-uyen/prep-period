// items/PrintProblem.tsx
import type { Theme } from "@emotion/react";
import type { Problem, ResponseArea } from "../../types/lesson";
import { Box, type SxProps } from "@mui/material";
import { printSx } from "../print/printStyles";
import { ProblemAnswer, ProblemExplanation, ProblemText } from "./problemParts";
import ResponseAreaRenderer from "../print/ResponseAreaRenderer";
import { mergeSx } from "../../utils/mergeSx";

interface PrintProblemProps {
  problem: Problem;
  area?: ResponseArea;
  showArea?: boolean;
  showAnswer?: boolean;
  showExplanation?: boolean;
  sx?: SxProps<Theme>;
  answerSx?: SxProps<Theme>;
}

export default function PrintProblem({
  problem, area, showArea = true, showAnswer, showExplanation, sx, answerSx,
}: PrintProblemProps) {

  return (
    <Box sx={mergeSx(printSx.problem, sx)}>
      <Box sx={printSx.problemRow}>
        {problem.position != null && <strong>{`${problem.position + 1})`}</strong>}
        <Box>
          <ProblemText>{problem.problem}</ProblemText>
          {showArea && <ResponseAreaRenderer area={area} />}
          {showAnswer && <ProblemAnswer sx={answerSx}>{problem.solution}</ProblemAnswer>}
          {showExplanation && <ProblemExplanation>{problem.explanation}</ProblemExplanation>}
        </Box>
      </Box>
    </Box>
  );
}