import { ArrowBack, Construction } from "@mui/icons-material";
import { Box, Button, Container, Paper, Typography } from "@mui/material";
import { Link } from "react-router";

export default function Reflection() {
  return (
    <Box component="main" sx={{ minHeight: "70vh", py: { xs: 4, md: 7 } }}>
      <Container maxWidth="md">
        <Button component={Link} to="/" variant="outlined" color="primary" startIcon={<ArrowBack />} sx={{ mb: 4 }}>
          Back to Home
        </Button>
        <Paper elevation={0} sx={{ px: { xs: 3, md: 6 }, py: { xs: 6, md: 8 }, textAlign: "center" }}>
          <Box sx={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 2 }}>
            <Construction sx={{ fontSize: 64, color: "primary.main" }} />
            <Typography variant="h1" sx={{ fontSize: { xs: "2.4rem", md: "3.5rem" } }}>
              Under Construction
            </Typography>
            <Typography color="text.secondary">
              Lesson reflections are currently unavailable.
            </Typography>
          </Box>
        </Paper>
      </Container>
    </Box>
  );
}