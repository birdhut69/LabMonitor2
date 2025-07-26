import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import DashboardShell from './pages/DashboardShell';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(() => {
    return localStorage.getItem('labmonitor_logged_in') === 'true';
  });
  const [role, setRole] = useState(() => localStorage.getItem('labmonitor_role') || 'assistant');
  const [mode, setMode] = useState(() => localStorage.getItem('labmonitor_mode') || 'light');
  const navigate = useNavigate();

  useEffect(() => {
    if (!isLoggedIn) {
      navigate('/login');
    }
  }, [isLoggedIn, navigate]);

  const handleLogin = () => {
    localStorage.setItem('labmonitor_logged_in', 'true');
    setIsLoggedIn(true);
    navigate('/dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem('labmonitor_logged_in');
    setIsLoggedIn(false);
    navigate('/login');
  };

  const handleRoleChange = (newRole) => {
    setRole(newRole);
    localStorage.setItem('labmonitor_role', newRole);
  };

  const handleModeToggle = () => {
    const newMode = mode === 'light' ? 'dark' : 'light';
    setMode(newMode);
    localStorage.setItem('labmonitor_mode', newMode);
  };

  const theme = createTheme({
    palette: {
      mode,
    },
  });

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Routes>
        <Route path="/login" element={<LoginPage onLogin={handleLogin} />} />
        <Route path="/dashboard/*" element={isLoggedIn ? <DashboardShell onLogout={handleLogout} role={role} onRoleChange={handleRoleChange} mode={mode} onModeToggle={handleModeToggle} /> : <Navigate to="/login" />} />
        <Route path="*" element={<Navigate to={isLoggedIn ? "/dashboard" : "/login"} />} />
      </Routes>
    </ThemeProvider>
  );
}

export default App; 