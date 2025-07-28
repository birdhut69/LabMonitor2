import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import DashboardShell from './pages/DashboardShell';
import TestActivityLog from './test-activity-log';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';

const getDesignTokens = (mode) => ({
  palette: {
    mode,
    ...(mode === 'light'
      ? {
          // Light mode palette
          primary: { main: '#1976d2' },
          secondary: { main: '#ff9800' },
          background: {
            default: '#f5f7fa',
            paper: '#fff',
          },
          text: {
            primary: '#222',
            secondary: '#555',
          },
        }
      : {
          // Dark mode palette
          primary: { main: '#90caf9' },
          secondary: { main: '#ffb74d' },
          background: {
            default: '#181c24',
            paper: '#23293a',
          },
          text: {
            primary: '#f5f7fa',
            secondary: '#b0b8c1',
          },
        }),
  },
  typography: {
    fontFamily: 'Inter, Roboto, Arial, sans-serif',
    h4: { fontWeight: 800 },
    h6: { fontWeight: 700 },
    button: { textTransform: 'none', fontWeight: 600 },
  },
  shape: {
    borderRadius: 14,
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          transition: 'background 0.3s',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          boxShadow: mode === 'dark' ? '0 4px 32px 0 #0006' : '0 2px 12px 0 #1976d222',
          borderRadius: 18,
          transition: 'background 0.3s, box-shadow 0.3s',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          transition: 'background 0.2s, color 0.2s',
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          background: mode === 'dark' ? '#23293a' : '#fff',
        },
      },
    },
  },
});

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

  const handleLogin = (token, username, role) => {
    localStorage.setItem('labmonitor_logged_in', 'true');
    localStorage.setItem('labmonitor_token', token);
    localStorage.setItem('labmonitor_username', username);
    localStorage.setItem('labmonitor_role', role);
    setIsLoggedIn(true);
    setRole(role);
    navigate('/dashboard');
  };

  const handleLogout = () => {
    localStorage.removeItem('labmonitor_logged_in');
    localStorage.removeItem('labmonitor_token');
    localStorage.removeItem('labmonitor_username');
    localStorage.removeItem('labmonitor_role');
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

  const theme = createTheme(getDesignTokens(mode));

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Routes>
        <Route path="/login" element={<LoginPage onLogin={handleLogin} />} />
        <Route path="/dashboard/*" element={isLoggedIn ? <DashboardShell onLogout={handleLogout} role={role} onRoleChange={handleRoleChange} mode={mode} onModeToggle={handleModeToggle} /> : <Navigate to="/login" />} />
        <Route path="/test-logs" element={<TestActivityLog />} />
        <Route path="*" element={<Navigate to={isLoggedIn ? "/dashboard" : "/login"} />} />
      </Routes>
    </ThemeProvider>
  );
}

export default App; 