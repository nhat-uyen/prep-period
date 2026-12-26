// Paper width, margins, font, title, name/date line

import type { ReactNode } from "react";
import type { PrintSettings } from "../../types/print";
import { Box, Typography } from "@mui/material";
import { getPageSx, printSx } from "./printStyles";

interface Props {
  settings: PrintSettings;
  title: string;
  tag?: string;
  subtitle?: string;
  showHeader?: boolean;
  children: ReactNode;
}

export default function PrintPage({ settings, title, tag, subtitle, showHeader = false, children }: Props) {
  const { header } = settings;
  const hasHeader = showHeader && (header.name || header.date || header.period);

  return (
    <Box sx={getPageSx(settings)}>
      {hasHeader && (
        <Box sx={printSx.header}>
          {header.name && <span>Name: ____________________</span>}
          {header.date && <span>Date: ____________________</span>}
          {header.period && <span>Period: _______</span>}
        </Box>
      )}
      <Typography variant="h5" component="h1" gutterBottom>
        {title}
        {tag && <Box component="span" sx={printSx.answerKeyLabel}>{tag}</Box>}
      </Typography>
      {subtitle && <Box sx={printSx.caption}>{subtitle}</Box>}
      {children}
    </Box>
  );
}
