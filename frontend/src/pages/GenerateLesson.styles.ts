import type { SxProps, Theme } from "@mui/material";

export const pageSx: SxProps<Theme> = {
  py: { xs: 4, md: 7 },
};

export const headingSx: SxProps<Theme> = {
  mb: 4,
};

export const backButtonSx: SxProps<Theme> = {
  alignSelf: "flex-start",
};

export const pageTitleSx: SxProps<Theme> = {
  fontSize: { xs: "2.6rem", md: "4rem" },
};

export const lessonFormSx = (hasLesson: boolean): SxProps<Theme> => ({
  display: hasLesson ? "none" : "block",
});

export const savedLessonActionsSx: SxProps<Theme> = {
  mt: 3,
  alignItems: { xs: "stretch", sm: "center" },
  scrollMarginTop: 2,
};

export const savedLessonAlertSx: SxProps<Theme> = {
  flexGrow: 1,
};

export const unsavedLessonActionsSx: SxProps<Theme> = {
  mt: 2,
  flexWrap: "wrap",
};
