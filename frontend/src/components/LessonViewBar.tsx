import { Monitor, Print } from "@mui/icons-material";
import { Stack, Tab, Tabs, ToggleButton, ToggleButtonGroup } from "@mui/material";
import type { SyntheticEvent } from "react";
import type { Audience, Format, PrintCopy } from "../types/print";

type LessonViewBarProps = {
  audience: Audience;
  format: Format;
  copy: PrintCopy;
  onAudienceChange: (audience: Audience) => void;
  onFormatChange: (format: Format) => void;
  onCopyChange: (copy: PrintCopy) => void;
};

export default function LessonViewBar({ audience, format, copy, onAudienceChange, onFormatChange, onCopyChange }: LessonViewBarProps) {

  return (
    <Stack
      direction={{ xs: "column", md: "row" }}
      spacing={2}
      sx={{
        mt: 3, mb: 2,
        alignItems: { xs: "stretch", md: "center" },
        justifyContent: "space-between",
        borderBottom: "1px solid",
        borderColor: "divider",
      }}
    >
      <Tabs value={audience}
        onChange={(_: SyntheticEvent, next: Audience) => onAudienceChange(next)}
        sx={{ "& .MuiTabs-indicator": { backgroundColor: "primary.main" } }}
      >
        <Tab label="Teacher" value="teacher" />
        <Tab label="Student" value="student" />
      </Tabs>
      <Stack direction="row" spacing={1.5} sx={{ alignItems: "center", flexWrap: "wrap", pb: { xs: 1, md: 0 } }}>
        <ToggleButtonGroup
          exclusive
          size="small"
          value={format}
          aria-label="lesson format"
          onChange={(_: SyntheticEvent, next: Format | null) => {
            if (next) onFormatChange(next);
          }}

          sx={{
            "& .MuiToggleButton-root": {
              textTransform: "none",
              fontWeight: 600,
              px: 2, gap: 1,
              color: "text.primary",
              borderColor: "divider",
            },
            "& .Mui-selected, & .Mui-selected.hover": {
              backgroundColor: "coral",
              color: "primary.contrastText",
            },
            "& .Mui-diabled": { color: "text.disabled" },
          }}
        >
          <ToggleButton value="screen">
            <Monitor fontSize="small" />
            On screen
          </ToggleButton>
          <ToggleButton value="print">
            <Print fontSize="small" />
            Print layout
          </ToggleButton>
        </ToggleButtonGroup>
        {audience === "teacher" && format === "print" && (
          <ToggleButtonGroup
            exclusive
            size="small"
            value={copy}
            aria-label="Teacher print copy"
            onChange={(_: SyntheticEvent, next: PrintCopy | null) => {
              if (next) onCopyChange(next);
            }}
            sx={{
              "& .MuiToggleButton-root": {
                textTransform: "none",
                fontWeight: 600,
                px: 2
              },
              "& .Mui-selected, & .Mui-selected.hover": {
                backgroundColor: "coral",
                color: "primary.contrastText",
              },
            }}
          >
            <ToggleButton value="plan">Lesson plan</ToggleButton>
            <ToggleButton value="work">With Workspace</ToggleButton>
            <ToggleButton value="key">Answer key</ToggleButton>
          </ToggleButtonGroup>
        )}
      </Stack>
    </Stack>
  );
}