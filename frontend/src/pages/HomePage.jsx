import React from "react";
import { useNavigate } from "react-router-dom"; // Import useNavigate
import {  Typography, Box, Button } from "@mui/material";
import Navbar from "../components/Navbar";
import StockSearch from "../components/StockSearch";
import { Rocket, BarChart3, Brain } from "lucide-react";

const HomePage = () => {
  const navigate = useNavigate(); // Initialize navigate

  const handleGetStartedClick = () => {
    navigate("/get-started"); // Navigate to the GetStartedPage
  };

  return (
    <>
        <Box sx={{ mb: 7 }}>
    <Navbar />
  </Box>

      <Box
        sx={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          minHeight: "100vh",
          bgcolor: "#101418",
          px: 3,
          textAlign: "center",
        }}
      >
        <Typography
          variant="h2"
          fontWeight="bold"
          sx={{ fontFamily: "Poppins, sans-serif", color: "#F9F9F9", mb: 1 }}
        >
          OuroFi
        </Typography>

        <Typography
          variant="h6"
          sx={{ fontFamily: "Poppins, sans-serif", color: "#D0D0D0", maxWidth: 600, mb: 4 }}
        >
          Your AI-Powered Automated Trading Agent. Analyze, Predict, and Execute trades intelligently – all with minimal human intervention.
        </Typography>

        <Button
          variant="contained"
          size="large"
          sx={{
            backgroundColor: "#00C896",
            color: "#000",
            fontWeight: "bold",
            borderRadius: "30px",
            px: 4,
            py: 1.5,
            mb: 6,
            "&:hover": {
              backgroundColor: "#00B286",
            },
          }}
          startIcon={<Rocket />}
          onClick={handleGetStartedClick} // Add click handler
        >
          Get Started
        </Button>

        {/* Optional: Features section */}
        <Box
          sx={{
            display: "flex",
            gap: 4,
            flexWrap: "wrap",
            justifyContent: "center",
            maxWidth: "1000px",
          }}
        >
          <FeatureCard icon={<BarChart3 />} title="Market Analysis" description="Live data streaming and historical trend evaluations for smarter decisions." />
          <FeatureCard icon={<Brain />} title="AI Trading" description="Utilize machine learning models to forecast profitable opportunities." />
          <FeatureCard icon={<Rocket />} title="Auto Execution" description="Seamless buy/sell execution with intelligent risk management." />
        </Box>

        {/* You can keep this or replace with a different component */}
        <Box mt={6}>
          <StockSearch />
        </Box>
      </Box>
    </>
  );
};

const FeatureCard = ({ icon, title, description }) => (
  <Box
    sx={{
      bgcolor: "#1C1F24",
      borderRadius: "20px",
      p: 4,
      textAlign: "left",
      color: "#FFF",
      minWidth: 260,
      flex: 1,
      maxWidth: 300,
      boxShadow: "0 0 20px rgba(0,0,0,0.2)",
    }}
  >
    <Box sx={{ fontSize: 40, mb: 1 }}>{icon}</Box>
    <Typography variant="h6" fontWeight="bold" gutterBottom>
      {title}
    </Typography>
    <Typography variant="body2" color="#BBB">
      {description}
    </Typography>
  </Box>
);

export default HomePage;
