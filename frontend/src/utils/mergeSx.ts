// Allows pieces to be adjustable
// Each pieces gets 2 styles: default from printStyles.ts, and an optional sx prop that can override the default styles

import type { SxProps, Theme } from "@mui/material";

export function mergeSx(base: SxProps<Theme>, extra?: SxProps<Theme>): SxProps<Theme> {
  // if extras is an array, merge them all together, otherwise just merge the single extra
  const extras = extra ? (Array.isArray(extra) ? extra : [extra]) : [];
  return [base, ...extras] as SxProps<Theme>;
}