// for text that contains text and math symbols

import { Box, type SxProps, type Theme } from "@mui/material";
import type { ElementType } from "react";
import { printSx } from "../print/printStyles";
import MathText from "../MathText";
import { mergeSx } from "../../utils/mergeSx";

interface Props {
  children: string;
  component?: ElementType;
  sx?: SxProps<Theme>;
}

export default function PrintMath({ children, component = "div", sx }: Props) {
  return (
    <Box component={component} sx={mergeSx(printSx.math, sx)}>
      <MathText>{children}</MathText>
    </Box>
  );
}