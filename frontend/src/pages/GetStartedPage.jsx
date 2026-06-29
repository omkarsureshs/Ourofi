import React, { useState, useEffect } from "react";
import { Box, Typography, Button, CircularProgress } from "@mui/material";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import SearchAndSelect from "../components/SearchAndSelect";
import Navbar from "../components/Navbar"; // ✅ Import Navbar

const GetStartedPage = () => {
  const [selectedStocks, setSelectedStocks] = useState([]);
  const [randomStocks, setRandomStocks] = useState([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const API_BASE_URL = "http://127.0.0.1:8000/api";

  // Retrieve logged-in user from localStorage
  const user = localStorage.getItem("user");

  // Create the 'codefest' user if not already in localStorage
  useEffect(() => {
    if (!user) {
      // If no user is found in localStorage, create the 'codefest' user
      localStorage.setItem("user", "codefest");

      // Create user stocks data for 'codefest' user if not present
      const userStocks = JSON.parse(localStorage.getItem("userStocks")) || {};
      if (!userStocks["codefest"]) {
        userStocks["codefest"] = []; // Initialize with no stocks selected
        localStorage.setItem("userStocks", JSON.stringify(userStocks));
      }
    }
  }, [user]);

  useEffect(() => {
    const fetchRandomStocks = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/random-stocks/`);
        if (response.data.success) {
          setRandomStocks(response.data.data);
        } else {
          setRandomStocks([]);
        }
      } catch (error) {
        console.error("Error fetching random stocks:", error);
      }
    };
    fetchRandomStocks();
  }, []);

  const handleStockSelect = (stock) => {
    setSelectedStocks((prevSelected) =>
      prevSelected.some((item) => item.ticker === stock.ticker)
        ? prevSelected.filter((item) => item.ticker !== stock.ticker)
        : [...prevSelected, stock]
    );
  };

  const handleSubmit = () => {
    setLoading(true);

    // Save selected stocks for the logged-in user in localStorage
    if (user) {
      const userStocks = JSON.parse(localStorage.getItem("userStocks")) || {};
      userStocks[user] = selectedStocks; // Save selected stocks for this user
      localStorage.setItem("userStocks", JSON.stringify(userStocks));
    }

    setTimeout(() => {
      setLoading(false);
      navigate("/dashboard");
    }, 1000);
  };

  return (
    <>
      {/* ✅ Navbar */}
      <Box sx={{ mb: 7 }}>
        <Navbar />
      </Box>

      <Box
        sx={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          minHeight: "100vh",
          bgcolor: "#101418",
          px: 3,
          py: 6,
          textAlign: "center",
        }}
      >
        <Typography
          variant="h3"
          fontWeight="bold"
          sx={{ fontFamily: "Poppins, sans-serif", color: "#F9F9F9", mb: 2 }}
        >
          Get Started with OuroFi
        </Typography>

        <Typography
          variant="h6"
          sx={{
            fontFamily: "Poppins, sans-serif",
            color: "#D0D0D0",
            maxWidth: 600,
            mb: 4,
          }}
        >
          Select stocks to begin your AI-powered trading journey. Search or pick from the suggestions below.
        </Typography>

        <Box sx={{ width: "100%", maxWidth: 700 }}>
          <SearchAndSelect onStockSelect={handleStockSelect} selectedStocks={selectedStocks} />
        </Box>

        <Box sx={{ mt: 5 }}>
          <Typography variant="h6" sx={{ color: "white", mb: 2 }}>
            Or choose from these suggestions:
          </Typography>

          {randomStocks.length > 0 ? (
            <Box
              sx={{
                display: "flex",
                flexWrap: "wrap",
                gap: 2,
                justifyContent: "center",
              }}
            >
              {randomStocks.map((stock) => {
                const isSelected = selectedStocks.some((item) => item.ticker === stock.ticker);
                return (
                  <Box
                    key={stock.ticker}
                    onClick={() => handleStockSelect(stock)}
                    sx={{
                      backgroundColor: isSelected ? "#FFF" : "#1C1F24",
                      color: isSelected ? "#000" : "#FFF",
                      px: 3,
                      py: 2,
                      borderRadius: "12px",
                      boxShadow: "0px 4px 12px rgba(0, 0, 0, 0.2)",
                      fontWeight: "bold",
                      minWidth: 240,
                      textAlign: "center",
                      cursor: "pointer",
                      border: "1px solid",
                      borderColor: isSelected ? "#000" : "#444",
                      transition: "0.3s",
                      "&:hover": {
                        backgroundColor: isSelected ? "#f2f2f2" : "#2a2e35",
                      },
                    }}
                  >
                    {stock.name} ({stock.ticker})
                  </Box>
                );
              })}
            </Box>
          ) : (
            <CircularProgress sx={{ color: "#00C896" }} />
          )}
        </Box>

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
            mt: 5,
            "&:hover": {
              backgroundColor: "#00B286",
            },
          }}
          onClick={handleSubmit}
          disabled={loading || selectedStocks.length === 0}
        >
          {loading ? "Saving..." : "Save and Proceed"}
        </Button>
      </Box>
    </>
  );
};

export default GetStartedPage;
