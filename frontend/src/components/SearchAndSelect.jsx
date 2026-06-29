import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import StockSearch from "../components/StockSearch";
import {
  Box,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Snackbar,
  Alert,
} from "@mui/material";
import AddCircleIcon from "@mui/icons-material/AddCircle";
import SearchIcon from "@mui/icons-material/Search";
import CloseIcon from "@mui/icons-material/Close";

const SearchAndSelect = ({ onStockSelect, selectedStocks = [] }) => {
  const [selectedStockList, setSelectedStockList] = useState(selectedStocks);
  const [confirmDialogOpen, setConfirmDialogOpen] = useState(false);
  const [pendingStock, setPendingStock] = useState(null);
  const [toastOpen, setToastOpen] = useState(false);
  const navigate = useNavigate();

  const handleStockChange = (stock) => {
    const isSelected = selectedStockList.some((item) => item.ticker === stock.ticker);
    const updatedList = isSelected
      ? selectedStockList.filter((item) => item.ticker !== stock.ticker)
      : [stock, ...selectedStockList];

    setSelectedStockList(updatedList);
    onStockSelect(stock);

    // Show toast
    setToastOpen(true);
  };

  const handleRequestAdd = (stock) => {
    setPendingStock(stock);
    setConfirmDialogOpen(true);
  };

  const handleConfirmAdd = () => {
    if (pendingStock) {
      handleStockChange(pendingStock);
      setConfirmDialogOpen(false);
      setPendingStock(null);
    }
  };

  const handleToastClose = () => {
    setToastOpen(false);
  };

  const handleView = () => {
    setConfirmDialogOpen(false);
    navigate(`/stock/${pendingStock?.ticker}`);
  };

  return (
    <Box>
      {/* Stock Search */}
      <StockSearch onStockSelect={handleRequestAdd} />

      {/* Selected Stocks */}
      {selectedStockList.length > 0 && (
        <Box sx={{ mt: 4 }}>
          <Typography variant="h6" sx={{ color: "white", mb: 2 }}>
            Selected Stocks:
          </Typography>
          <Box sx={{ display: "flex", flexWrap: "wrap", gap: 2 }}>
            {selectedStockList.map((stock) => (
              <Box
                key={stock.ticker}
                sx={{
                  backgroundColor: "#FFF",
                  color: "#000",
                  px: 3,
                  py: 2,
                  borderRadius: "12px",
                  boxShadow: "0px 4px 12px rgba(0, 0, 0, 0.2)",
                  fontWeight: "bold",
                  minWidth: 240,
                  textAlign: "center",
                  cursor: "pointer",
                  border: "1px solid #000",
                  transition: "0.3s",
                  "&:hover": {
                    backgroundColor: "#f2f2f2",
                  },
                }}
                onClick={() => navigate(`/stock/${stock.ticker}`)}
              >
                {stock.name} ({stock.ticker})
              </Box>
            ))}
          </Box>
        </Box>
      )}

      {/* Confirmation Dialog */}
      <Dialog
        open={confirmDialogOpen}
        onClose={() => setConfirmDialogOpen(false)}
        PaperProps={{
          sx: {
            borderRadius: 3,
            bgcolor: "#1C1F24",
            color: "#FFF",
            p: 3,
            minWidth: 360,
            maxWidth: "90%",
          },
        }}
      >
        <DialogTitle sx={{ fontWeight: "bold", color: "#00C896" }}>
          Add to Trading List?
        </DialogTitle>

        <DialogContent sx={{ pb: 2 }}>
          <Typography sx={{ fontSize: 16 }}>
            What would you like to do with{" "}
            <strong>
              {pendingStock?.name} ({pendingStock?.ticker})
            </strong>?
          </Typography>
        </DialogContent>

        <DialogActions
          sx={{ display: "flex", justifyContent: "space-between", mt: 2, gap: 1 }}
        >
          <Button
            onClick={handleView}
            variant="outlined"
            startIcon={<SearchIcon />}
            sx={{
              borderColor: "#00C896",
              color: "#00C896",
              fontWeight: "bold",
              textTransform: "none",
              "&:hover": {
                backgroundColor: "rgba(0, 200, 150, 0.1)",
              },
            }}
          >
            View Details
          </Button>

          <Button
            onClick={handleConfirmAdd}
            variant="contained"
            startIcon={<AddCircleIcon />}
            sx={{
              backgroundColor: "#00C896",
              color: "#000",
              fontWeight: "bold",
              textTransform: "none",
              "&:hover": {
                backgroundColor: "#00B286",
              },
            }}
          >
            Add
          </Button>

          <Button
            onClick={() => setConfirmDialogOpen(false)}
            color="error"
            startIcon={<CloseIcon />}
            sx={{
              fontWeight: "bold",
              textTransform: "none",
            }}
          >
            Cancel
          </Button>
        </DialogActions>
      </Dialog>

      {/* Toast Notification */}
      <Snackbar
        open={toastOpen}
        autoHideDuration={3000}
        onClose={handleToastClose}
        anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
      >
        <Alert
          onClose={handleToastClose}
          severity="success"
          variant="filled"
          sx={{ backgroundColor: "#00C896", color: "#000", fontWeight: "bold" }}
        >
          Stock added to your trading list!
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default SearchAndSelect;
