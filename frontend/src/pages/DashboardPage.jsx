import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  Box,
  Typography,
  Grid,
  Card,
  Button,
  CircularProgress,
  Snackbar,
  Alert
} from "@mui/material";
import { TrendingUp, TrendingDown, DollarSign } from "lucide-react";
import StockChart from "../components/StockChart";
import Navbar from "../components/Navbar";
import { Pie, Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  LineElement,
  CategoryScale,
  LinearScale,
  PointElement
} from "chart.js";

ChartJS.register(
  Title,
  Tooltip,
  Legend,
  PointElement,
  ArcElement,
  LineElement,
  CategoryScale,
  LinearScale
);

const DashboardPage = () => {
  const [userData, setUserData] = useState(null);
  const [botLogs, setBotLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMsg, setSnackbarMsg] = useState("");
  const [snackbarSeverity, setSnackbarSeverity] = useState("success");

  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/api/user-data/")
      .then((res) => setUserData(res.data))
      .catch((err) => console.error(err));

    fetchBotLogs();
  }, []);

  const fetchBotLogs = async () => {
    try {
      const response = await axios.get("http://127.0.0.1:8000/bot/get-bot-logs/");
      setBotLogs(response.data);
    } catch (error) {
      console.error("Error fetching bot logs:", error);
    }
  };

  const handleBotAction = async (stockName) => {
    setLoading(true);
    try {
      const response = await axios.get(`http://127.0.0.1:8000/bot/auto-trade/${stockName}/`);
      fetchBotLogs();
      setSnackbarMsg(response.data.message || "Trade executed successfully.");
      setSnackbarSeverity("success");
    } catch (error) {
      const errMsg =
        error.response?.data?.error || "Something went wrong while executing the trade.";
      setSnackbarMsg(errMsg);
      setSnackbarSeverity("error");
    } finally {
      setSnackbarOpen(true);
      setLoading(false);
    }
  };

  const handleSnackbarClose = () => {
    setSnackbarOpen(false);
  };

  if (!userData) {
    return (
      <Box p={4}>
        <Typography>Loading...</Typography>
      </Box>
    );
  }

  const { username, net_worth, profit_loss, stocks } = userData;

  const pieChartData = {
    labels: stocks.map((stock) => stock.ticker),
    datasets: [
      {
        data: stocks.map((stock) => stock.current_price * stock.quantity),
        backgroundColor: ["#00C896", "#F44336", "#FFD700", "#4CAF50", "#2196F3"]
      }
    ]
  };

  const lineChartData = {
    labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"],
    datasets: [
      {
        label: "Net Worth",
        data: [90000, 94000, 98000, 100000, 103000, 105000, net_worth],
        borderColor: "#00C896",
        fill: false,
        tension: 0.1
      }
    ]
  };

  return (
    <Box
      sx={{
        display: "flex",
        minHeight: "100vh",
        bgcolor: "#101418",
        color: "#FFF",
        px: 4,
        py: 6,
        fontFamily: "Poppins, sans-serif"
      }}
    >
      <Box sx={{ flexGrow: 1, p: 3, bgcolor: "#101418" }}>
        <Navbar username={username} />

        {/* Trigger Bot Action */}
        <Grid container spacing={4} mb={6}>
          <Grid item xs={12}>
            <Card
              sx={{
                bgcolor: "#1C1F24",
                p: 3,
                borderRadius: 3,
                boxShadow: "0 0 12px rgba(0,0,0,0.3)"
              }}
            >
              <Typography variant="h6" mb={2}>
                Trigger Bot Action
              </Typography>
              {new Date().getDay() === 0 ? (
                <Typography color="error" fontWeight="bold">
                  🛑 Markets are closed right now.
                </Typography>
              ) : (
                <Button
                  variant="contained"
                  color="primary"
                  onClick={() => handleBotAction("RELIANCE")}
                  disabled={loading}
                  sx={{ mb: 1 }}
                >
                  {loading ? (
                    <CircularProgress size={24} color="inherit" />
                  ) : (
                    "⚙️ Analyzing and Trading"
                  )}
                </Button>
              )}
            </Card>
          </Grid>
        </Grid>

        {/* Summary Cards */}
        <Grid container spacing={4} mb={4}>
          <Grid item xs={12} md={4}>
            <SummaryCard
              icon={<DollarSign size={28} />}
              label="Net Worth"
              value={`₹ ${net_worth.toLocaleString()}`}
            />
          </Grid>
          <Grid item xs={12} md={4}>
            <SummaryCard
              icon={<TrendingUp size={28} />}
              label="Profit / Loss"
              value={`₹ ${profit_loss.toLocaleString()}`}
            />
          </Grid>
          <Grid item xs={12} md={4}>
            <SummaryCard
              icon={<TrendingDown size={28} />}
              label="Stocks Owned"
              value={stocks.length}
            />
          </Grid>
        </Grid>

        {/* Pie Chart + Line Chart */}
        <Grid container spacing={4} mb={4}>
          <Grid item xs={12} md={6}>
            <Card
              sx={{
                bgcolor: "#1C1F24",
                color: "#FFF",
                borderRadius: 3,
                p: 2,
                height: 300,
                display: "flex",
                flexDirection: "column",
                justifyContent: "center",
                boxShadow: "0 0 12px rgba(0,0,0,0.3)"
              }}
            >
              <Typography variant="subtitle1" mb={2}>
                Net Worth Distribution
              </Typography>
              <Box sx={{ flexGrow: 1 }}>
                <Pie
                  data={pieChartData}
                  options={{
                    plugins: { legend: { display: false } },
                    maintainAspectRatio: false
                  }}
                />
              </Box>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card
              sx={{
                bgcolor: "#1C1F24",
                borderRadius: 3,
                p: 2,
                height: 300,
                boxShadow: "0 0 12px rgba(0,0,0,0.3)"
              }}
            >
              <Typography variant="subtitle1" mb={2}>
                Net Worth Trend
              </Typography>
              <Line
                data={lineChartData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false
                }}
              />
            </Card>
          </Grid>
        </Grid>

        {/* Stock Charts */}
        <Box mb={6}>
          <Typography variant="h6" mb={2}>
            Stock Charts
          </Typography>
          <Grid container spacing={4}>
            {["JLL", "TATAMOTORS", "RELIANCE"].map((stockCode) => (
              <Grid item xs={12} md={4} key={stockCode}>
                <Box
                  sx={{
                    bgcolor: "#1C1F24",
                    borderRadius: 3,
                    p: 2,
                    boxShadow: "0 0 12px rgba(0,0,0,0.3)",
                    height: 300
                  }}
                >
                  <StockChart stockCode={stockCode} />
                </Box>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* Bot Logs */}
        <Box mb={6}>
          <Typography variant="h6" mb={2}>
            Bot Logs
          </Typography>
          <Box sx={{ maxHeight: 300, overflowY: "auto" }}>
            {botLogs.length > 0 ? (
              botLogs.map((log, index) => (
                <Card key={index} sx={{ mb: 2, p: 2, bgcolor: "#1C1F24" }}>
                  <Typography variant="body2" fontWeight="bold">
                    {log.stock} - {log.action}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    Order ID: {log.order_id}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    Status: {log.status}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    {log.timestamp}
                  </Typography>
                </Card>
              ))
            ) : (
              <Typography>No bot logs available.</Typography>
            )}
          </Box>
        </Box>

        {/* Snackbar for messages */}
        <Snackbar
          open={snackbarOpen}
          autoHideDuration={6000}
          onClose={handleSnackbarClose}
          anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
        >
          <Alert
            onClose={handleSnackbarClose}
            severity={snackbarSeverity}
            variant="filled"
            sx={{ width: "100%" }}
          >
            {snackbarMsg}
          </Alert>
        </Snackbar>
      </Box>
    </Box>
  );
};

const SummaryCard = ({ icon, label, value }) => (
  <Card
    sx={{
      bgcolor: "#1C1F24",
      color: "#FFF",
      borderRadius: 3,
      p: 3,
      boxShadow: "0 0 10px rgba(0,0,0,0.3)"
    }}
  >
    <Box display="flex" alignItems="center" gap={2}>
      <Box
        sx={{
          bgcolor: "#00C896",
          p: 1.2,
          borderRadius: 2,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: "#000"
        }}
      >
        {icon}
      </Box>
      <Box>
        <Typography variant="body2" color="#BBB">
          {label}
        </Typography>
        <Typography variant="h6" fontWeight="bold">
          {value}
        </Typography>
      </Box>
    </Box>
  </Card>
);

export default DashboardPage;
