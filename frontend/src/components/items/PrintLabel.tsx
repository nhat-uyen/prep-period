import { Box, type SxProps, type Theme } from "@mui/material";
import { mergeSx } from "../../utils/mergeSx";
import { printSx } from "../print/printStyles";
import PrintText from "./PrintText";

interface Props {
  children: string;
  sx?: SxProps<Theme>;
}

export default function PrintLabel({ children, sx }: Props) {
  return (
    <Box sx={mergeSx(printSx.planLabel, sx)}>
      <PrintText>{children}</PrintText>
    </Box>
  );
}