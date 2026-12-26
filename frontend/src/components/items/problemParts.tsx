// functions for displaying each part of the problem

import { Box, type SxProps, type Theme } from "@mui/material";
import PrintMath from "./PrintMath";
import { mergeSx } from "../../utils/mergeSx";
import { printSx } from "../print/printStyles";
import PrintText from "./PrintText";
import type { Note } from "../../types/lesson";
import { notesMarkdown } from "../../utils/noteMarkdown";

// Why add null here?
// Every part returns null when it has nothing to show, 
// so callers don't need && problem.explanation && checks, 
// and a missing explanation can never print as "null."

interface PartProps {
  children?: string | null;
  sx?: SxProps<Theme>;
}

// --- set-level parts ---
export function ProblemSetQuestion({ children, sx }: PartProps) {
  if (!children) return null;
  return <PrintMath sx={mergeSx(printSx.question, sx)}>{children}</PrintMath>;
}

export function ProblemSetInstructions({ children, sx }: PartProps) {
  if (!children) return null;
  return <PrintMath sx={mergeSx(printSx.instructions, sx)}>{children}</PrintMath>;
}


export function ProblemSetNotes({ notes, sx }: { notes: Note[], sx?: SxProps<Theme> }) {
  if (notes.length === 0) return null;
  return <PrintMath sx={mergeSx(printSx.text, sx)}>{notesMarkdown(notes, "Notes:")}</PrintMath>;
}

//  --- problem-level parts ---
export function ProblemText({ children, sx }: PartProps) {
  if (!children) return null;
  return <PrintMath sx={mergeSx(printSx.math, sx)}>{children}</PrintMath>
}
export function ProblemAnswer({ children, sx }: PartProps) {
  if (!children) return null;
  return (
    <Box sx={mergeSx(printSx.answer, sx)}>
      <PrintText>
        <strong>Answer:</strong>
      </PrintText>
      <PrintMath>{children}</PrintMath>
    </Box>
  );
}

export function ProblemExplanation({ children, sx }: PartProps) {
  if (!children) return null;
  return <PrintMath sx={mergeSx(printSx.explanation, sx)}>{children}</PrintMath>;
}