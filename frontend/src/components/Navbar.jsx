import React, { useState, useEffect } from "react";
import { AppBar, Toolbar, Typography, Box, Button, Menu, MenuItem, IconButton } from "@mui/material";
import { Link, useLocation, useNavigate } from "react-router-dom";
import StockSearch from "./StockSearch";
import AccountCircleIcon from "@mui/icons-material/AccountCircle";
import DashboardIcon from "@mui/icons-material/Dashboard";
import ExitToAppIcon from "@mui/icons-material/ExitToApp";

const Navbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  
  // Track the current user and login state
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [anchorEl, setAnchorEl] = useState(null);
  
  useEffect(() => {
    const user = localStorage.getItem("user");
    setIsLoggedIn(user !== null);  // Check if the user is logged in
  }, []);

  const isStockDetailsPage = location.pathname.startsWith("/stock/");
  const colors = {
    headerBg: "#FFFFFF",
    textColor: "#000000",
    hoverColor: "#555555",
  };

  const handleProfileClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleLogout = () => {
    localStorage.removeItem("user");
    setIsLoggedIn(false);
    navigate("/login");
    handleMenuClose();
  };

  return (
    <AppBar
      position="fixed"
      sx={{
        bgcolor: colors.headerBg,
        boxShadow: "0 2px 10px rgba(0,0,0,0.05)",
        zIndex: 1201,
        height: "60px",
        justifyContent: "center",
        paddingX: "24px",
        borderBottomLeftRadius: "10px",
        borderBottomRightRadius: "10px",
      }}
    >
      <Toolbar sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", minHeight: "0" }}>
        {/* Left: Logo */}
        <Link to="/" style={{ textDecoration: "none" }}>
          <Typography
            variant="h6"
            sx={{
              fontFamily: "Poppins, sans-serif",
              fontWeight: "bold",
              color: colors.textColor,
              cursor: "pointer",
            }}
          >
            OuroFi
          </Typography>
        </Link>

        {/* Center: StockSearch (only on stock details page) */}
        {isStockDetailsPage && (
          <Box sx={{ flexGrow: 1, mx: 4, display: "flex", justifyContent: "center" }}>
            <Box sx={{ width: 400 }}>
              <StockSearch isNavbar={true} />
            </Box>
          </Box>
        )}

        {/* Right: Navigation */}
        <Box sx={{ display: "flex", gap: 3 }}>
          <Button
            component={Link}
            to="/"
            sx={{
              color: colors.textColor,
              textTransform: "none",
              fontWeight: 500,
              fontSize: "15px",
              "&:hover": { color: colors.hoverColor },
            }}
          >
            Home
          </Button>
          <Button
            component={Link}
            to="/about"
            sx={{
              color: colors.textColor,
              textTransform: "none",
              fontWeight: 500,
              fontSize: "15px",
              "&:hover": { color: colors.hoverColor },
            }}
          >
            About Us
          </Button>
          {!isLoggedIn ? (
            <Button
              component={Link}
              to="/login"
              sx={{
                color: colors.textColor,
                textTransform: "none",
                fontWeight: 500,
                fontSize: "15px",
                "&:hover": { color: colors.hoverColor },
              }}
            >
              Login
            </Button>
          ) : (
            <IconButton
              sx={{ color: colors.textColor }}
              onClick={handleProfileClick}
            >
              <AccountCircleIcon fontSize="large" />
            </IconButton>
          )}
        </Box>
      </Toolbar>

      {/* Menu for profile options */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
        sx={{ mt: 2 }}
      >
        <MenuItem component={Link} to="/dashboard" onClick={handleMenuClose}>
          <DashboardIcon sx={{ mr: 2 }} /> Dashboard
        </MenuItem>
        <MenuItem onClick={handleLogout}>
          <ExitToAppIcon sx={{ mr: 2 }} /> Logout
        </MenuItem>
      </Menu>
    </AppBar>
  );
};

export default Navbar;
