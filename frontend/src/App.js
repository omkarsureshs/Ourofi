import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { CssBaseline } from "@mui/material";
import HomePage from "./pages/HomePage";
import GetStartedPage from "./pages/GetStartedPage"; // Updated import
import DashboardPage from "./pages/DashboardPage"; // New page for the dashboard
import StockDetailsPage from "./pages/StockDetailsPage";
import LoginPage from "./pages/LoginPage";

function App() {
  return (
    <Router>
      <CssBaseline />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/get-started" element={<GetStartedPage />} />
        <Route path="/dashboard" element={<DashboardPage />} /> {/* Dashboard route */}
        <Route path="/stock/:stockCode" element={<StockDetailsPage />} />
        <Route path="/login" element={<LoginPage />} />
      </Routes>
    </Router>
  );
}

export default App;
