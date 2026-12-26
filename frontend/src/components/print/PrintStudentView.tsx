import { Box, Typography } from "@mui/material";
import type { LessonDraft } from "../../types/lesson";
import { printSx } from "./printStyles";
import MathText from "../MathText";
import ResponseAreaRenderer from "./ResponseAreaRenderer";
import type { WorksheetItem, PrintSettings, WorksheetLayout } from "../../types/print";
import { DEFAULT_PRINT_SETTINGS } from "./printSettings";
import { useMemo } from "react";
import { buildDefaultLayout, buildProblemIndex, groupItems } from "../../types/worksheetLayout";
import PrintPage from "./PrintPage";
import PrintFlow from "./PrintFlow";
import PrintProblem from "../items/PrintProblem";
import { resolveArea } from "../../utils/resolveArea";

// This is for Student-facing print view of a lesson. 

interface Props {
  lesson: LessonDraft;
  settings?: PrintSettings;
  layout?: WorksheetLayout | null;
}

export default function PrintStudentView({ lesson, settings = DEFAULT_PRINT_SETTINGS, layout }: Props) {
  const { show_answers } = settings;

  const resolved = useMemo(() => layout?.items ?? buildDefaultLayout(lesson), [layout, lesson]);
  const problemRefs = useMemo(() => buildProblemIndex(lesson), [lesson]);
  const groups = useMemo(() => groupItems(resolved), [resolved])

  // Problems are numbered continuosly across the worksheet
  // References to deleted problems are skipped and don't use up a number
  const numbers = useMemo(() => {
    const map = new Map<WorksheetItem, number>();
    let n = 0;
    for (const item of resolved) {
      if (item.kind === "problem" && problemRefs.has(item.problem_uid)) map.set(item, ++n);
    }
    return map;
  }, [resolved, problemRefs])

  const renderFlowItem = (item: WorksheetItem, i: number) => {
    if (item.kind === "problem") {
      const ref = problemRefs.get(item.problem_uid);
      const number = numbers.get(item);
      if (!ref || number === undefined) return null;
      return (
        <PrintProblem
          key={i}
          problem={ref.problem}
          area={resolveArea(item.response_area, ref.problemSet.response_area)}
          showArea
          showAnswer={show_answers}
        />
      );
    }
    if (item.kind === "block") {
      return (
        <Box key={i} sx={printSx.problem}>
          <ResponseAreaRenderer area={item.area} />
          {item.caption && (
            <Box sx={printSx.caption}>
              <MathText>{item.caption}</MathText>
            </Box>
          )}
        </Box>
      );
    }
    return null;
  }

  const renderSingle = (item: WorksheetItem) => {
    switch (item.kind) {
      case "text":
        return item.variant === "heading"
          ? (<Typography variant="h6" component="h2" sx={printSx.activityTitle}>
            <MathText>{item.markdown}</MathText>
          </Typography>)
          : (<MathText>{item.markdown}</MathText>);
      case "page_break":
        return <Box sx={printSx.pageBreak} />;
      default:
        return null;
    }
  };

  return (
    <PrintPage
      settings={settings}
      title={lesson.title}
      tag={show_answers ? "Answer key" : undefined}
      showHeader={true}
    >
      {groups.map((group, gi) =>
        group.kind === "flow"
          ? (<PrintFlow key={gi} settings={settings}>
            {group.items.map(renderFlowItem)}
          </PrintFlow>)
          : (<Box key={gi}>{renderSingle(group.item)}</Box>)
      )}
    </PrintPage>
  );
}
