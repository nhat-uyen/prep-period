import { Box, type SxProps, type Theme } from "@mui/material";
import PrintText from "./PrintText";
import { printSx } from "../print/printStyles";
import PrintMath from "./PrintMath";

interface Props {
  label: string;
  items: string[];
  sx?: SxProps<Theme>;
}

export default function PrintList({ label, items, sx }: Props) {
  const shown = items.filter((item) => item.trim() !== "");
  if (shown.length === 0) return null;

  return (
    <Box sx={sx}>
      <Box sx={printSx.planLabel}>
        <PrintText>{label}</PrintText>
      </Box>
      <Box component="ul" sx={printSx.planList}>
        {shown.map((item, index) => (
          <li key={index}>
            <PrintMath component="span">{item}</PrintMath>
          </li>
        ))}
      </Box>
    </Box>
  );
}