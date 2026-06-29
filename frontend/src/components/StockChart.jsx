import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Bar,
} from "recharts";
import {
  ToggleButton,
  ToggleButtonGroup,
  Box,
  Typography,
  FormControlLabel,
  Checkbox,
} from "@mui/material";
import { format, parseISO } from "date-fns";

const StockChart = ({ stockCode }) => {
  const [data, setData] = useState([]);
  const [timeframe, setTimeframe] = useState("1Y");
  const [showVolume, setShowVolume] = useState(true);
  const [tickValues, setTickValues] = useState([]);

  const API_BASE_URL = "http://127.0.0.1:8000/api";

  useEffect(() => {
    fetchData();
  }, [stockCode, timeframe]);

  const fetchData = async () => {
    try {
      const url = `${API_BASE_URL}/stock/${stockCode}/history/?timeframe=${timeframe}`;
      const response = await axios.get(url);

      if (response.data.success) {
        let stockData = response.data.data || [];

        stockData = stockData
          .map((item) => ({
            Date: item.Date,
            Close: parseFloat(item.Close),
            Volume: parseFloat(item.Volume),
          }))
          .filter((item) => item.Date && !isNaN(item.Close));

        setData(stockData);
        updateTickValues(stockData);
      } else {
        setData([]);
        console.warn("API returned success: false");
      }
    } catch (error) {
      console.error("Error fetching historical data:", error);
    }
  };

  const updateTickValues = (data) => {
    if (data.length === 0) return setTickValues([]);
    const totalTicks = 5;
    const step = Math.floor(data.length / (totalTicks - 1));
    const selectedTicks = Array.from({ length: totalTicks }, (_, i) =>
      data[Math.min(i * step, data.length - 1)].Date
    );
    setTickValues(selectedTicks);
  };

  const formatXAxis = (tick) => format(parseISO(tick), "MMM yyyy");

  return (
    <Box
      sx={{
        textAlign: "center",
        padding: 3,
        bgcolor: "#1C1F24",
        borderRadius: 3,
        color: "#FFF",
        boxShadow: "0 0 12px rgba(0,0,0,0.4)",
      }}
    >
      <Typography variant="h6" sx={{ fontWeight: "bold", color: "#FFF", mb: 2 }}>
        {stockCode} Stock Chart
      </Typography>

      <ToggleButtonGroup
        value={timeframe}
        exclusive
        onChange={(event, newValue) => newValue && setTimeframe(newValue)}
        sx={{ justifyContent: "center", mb: 2, flexWrap: "wrap" }}
      >
        {["1M", "6M", "1Y", "3Y", "5Y", "10Y", "MAX"].map((option) => (
          <ToggleButton
            key={option}
            value={option}
            sx={{
              textTransform: "none",
              fontSize: "14px",
              fontWeight: "bold",
              color: "#BBB",
              borderColor: "#333",
              "&.Mui-selected": {
                bgcolor: "#00C896",
                color: "#000",
                borderColor: "#00C896",
              },
            }}
          >
            {option}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>

      <Box sx={{ display: "flex", justifyContent: "center", gap: 2, mb: 2 }}>
        <FormControlLabel
          control={
            <Checkbox
              checked={showVolume}
              onChange={() => setShowVolume(!showVolume)}
              sx={{
                color: "#00C896",
                "&.Mui-checked": { color: "#00C896" },
              }}
            />
          }
          label="Volume"
          sx={{ color: "#BBB" }}
        />
      </Box>

      <ResponsiveContainer width="100%" height={400}>
        <ComposedChart data={data}>
          <CartesianGrid stroke="#333" strokeWidth={0.5} vertical={false} />
          <XAxis
            dataKey="Date"
            ticks={tickValues}
            tickFormatter={formatXAxis}
            tick={{ fill: "#AAA", fontSize: 12 }}
            tickLine={false}
            axisLine={{ stroke: "#333" }}
          />
          {showVolume && (
            <YAxis
              yAxisId="left"
              hide = {true}
            />
          )}
          <YAxis
            yAxisId="right"
            orientation="right"
            tick={{ fill: "#AAA", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            content={({ label, payload }) =>
              payload?.length ? (
                <Box
                  sx={{
                    backgroundColor: "#1C1F24",
                    border: "1px solid #333",
                    padding: 1,
                    borderRadius: 2,
                    color: "#FFF",
                  }}
                >
                  <Typography variant="body2" sx={{ fontWeight: "bold", color: "#00C896" }}>
                    {label}
                  </Typography>
                  {payload.map((entry, i) => (
                    <Typography key={i} variant="body2" sx={{ color: "#FFF" }}>
                      {entry.dataKey === "Close"
                        ? `₹ ${entry.value.toFixed(2)}`
                        : `Vol: ${entry.value.toLocaleString()}`}
                    </Typography>
                  ))}
                </Box>
              ) : null
            }
          />
          {showVolume && (
            <Bar
              yAxisId="left"
              dataKey="Volume"
              fill="#00C896"
              opacity={0.15}
              barSize={4}
              name="Volume"
            />
          )}
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="Close"
            stroke="#00C896"
            strokeWidth={2}
            dot={false}
            name="Price (₹)"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </Box>
  );
};

export default StockChart;
