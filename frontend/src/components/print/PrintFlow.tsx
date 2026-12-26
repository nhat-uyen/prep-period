// A group of items that share columns

import type { ReactNode } from "react";
import type { PrintSettings } from "../../types/print";
import { Box } from "@mui/material";
import { getProblemsSx } from "./printStyles";

interface Props {
  settings: PrintSettings;
  children: ReactNode;
}

export default function PrintFlow({ settings, children }: Props) {
  return <Box sx={getProblemsSx(settings)}>
    {children}
  </Box>;
}