import { Box } from "@mui/material";
import type { SxProps, Theme } from "@mui/material";
import { mergeSx } from "../../utils/mergeSx";
import PrintMath from "./PrintMath";
import { printSx } from "../print/printStyles";
import PrintLabel from "./PrintLabel";

interface Props {
  prompt: string;
  lines?: number;
  sx?: SxProps<Theme>;
}

export default function NoteLines({ prompt, lines = 3, sx }: Props) {
  return (
    <Box sx={mergeSx(printSx.notesBlock, sx)}>
      <PrintLabel>Notes</PrintLabel>
      <PrintMath>{prompt}</PrintMath>
      {Array.from({ length: lines }).map((_, i) => (
        <Box key={i} sx={printSx.writingLine} />
      ))}
    </Box>
  );
}