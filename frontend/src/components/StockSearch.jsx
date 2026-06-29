import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import {
  TextField,
  Autocomplete,
  IconButton,
  Box,
  CircularProgress,
} from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";

const StockSearch = ({ isNavbar = false, onStockSelect }) => {
  const [stockName, setStockName] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const API_BASE_URL = "http://127.0.0.1:8000/api";

  const fetchSuggestions = async (query) => {
    if (!query) {
      setSuggestions([]);
      return;
    }
    try {
      setLoading(true);
      const response = await axios.get(
        `${API_BASE_URL}/suggestions/?q=${encodeURIComponent(query)}`
      );
      if (response.data.success) {
        setSuggestions(response.data.data);
      } else {
        setSuggestions([]);
      }
    } catch {
      setSuggestions([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (ticker) => {
    if (!ticker) return;
    const stock = suggestions.find((s) => s.ticker === ticker);
    if (onStockSelect && stock) {
      onStockSelect(stock);
    } else {
      navigate(`/stock/${ticker}`);
    }
  };

  return (
    <Box
      sx={{
        display: "flex",
        alignItems: "center",
        backgroundColor: "#1C1F24",
        borderRadius: "32px",
        padding: "8px 16px",
        width: isNavbar ? "400px" : "700px",
        maxWidth: "90%",
        height: isNavbar ? "45px" : "60px",
        boxShadow: isNavbar ? "none" : "0px 2px 10px rgba(0,0,0,0.4)",
        border: "2px solid transparent",
        transition: "0.3s",
        "&:hover": {
          borderColor: "#00C896",
        },
      }}
    >
<Autocomplete
  freeSolo
  disablePortal
  autoHighlight
  autoSelect
  options={suggestions}
  value={stockName}
  getOptionLabel={(option) =>
    typeof option === "string" ? option : option.name || ""
  }
  loading={loading}
  onInputChange={(event, newValue, reason) => {
    if (reason === "input") {
      setStockName(newValue);
      fetchSuggestions(newValue);
    }
  }}
  onChange={(event, newValue) => {
    const stock =
      typeof newValue === "string"
        ? suggestions.find((s) => s.name === newValue)
        : newValue;
    if (stock) {
      setStockName(stock.name);
      onStockSelect ? onStockSelect(stock) : handleSearch(stock.ticker);
    }
  }}
  renderInput={(params) => (
    <TextField
      {...params}
      placeholder="Search for stocks..."
      variant="standard"
      InputProps={{
        ...params.InputProps,
        disableUnderline: true,
        style: {
          fontSize: "16px",
          padding: "10px",
          height: "100%",
          color: "#FFF",
        },
        endAdornment: (
          <>
            {loading && <CircularProgress color="inherit" size={16} />}
            {params.InputProps.endAdornment}
          </>
        ),
      }}
      inputProps={{
        ...params.inputProps,
        style: {
          color: "#FFF",
        },
      }}
    />
  )}
  slotProps={{
    paper: {
      sx: {
        bgcolor: "#1C1F24",
        color: "#FFF",
        borderRadius: 2,
        mt: 1,
        boxShadow: "0 6px 12px rgba(0, 0, 0, 0.5)",
        "& .MuiAutocomplete-option": {
          borderBottom: "1px solid #333",
          fontSize: "15px",
          px: 2,
          py: 1.5,
          borderRadius: 1.5,
          transition: "0.2s",
          "&:hover": {
            bgcolor: "#00C896",
            color: "#FFF",
          },
          "&.Mui-focused": {
            bgcolor: "#00C896",
            color: "#FFF",
          },
        },
      },
    },
  }}
  sx={{
    width: "100%",
    "& .MuiAutocomplete-inputRoot": {
      color: "#FFF",
    },
    "& .MuiSvgIcon-root": {
      color: "#00C896",
    },
  }}
/>

      <IconButton
        onClick={() => handleSearch(stockName)}
        disabled={!stockName}
        sx={{
          color: "#00C896",
          ml: 1,
          "&:hover": {
            backgroundColor: "rgba(0, 200, 150, 0.1)",
          },
        }}
      >
        <SearchIcon />
      </IconButton>
    </Box>
  );
};

export default StockSearch;
