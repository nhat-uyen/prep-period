// for plain text, never goes through Math parser

import { Box, type SxProps, type Theme } from "@mui/material";
import type { ElementType, ReactNode } from "react";
import { mergeSx } from "../../utils/mergeSx";
import { printSx } from "../print/printStyles";

interface Props {
  children: ReactNode;
  component?: ElementType;
  sx?: SxProps<Theme>;
}

export default function PrintText({ children, component = "span", sx }: Props) {
  return (
    <Box component={component} sx={mergeSx(printSx.text, sx)}>
      {children}
    </Box>
  );
}