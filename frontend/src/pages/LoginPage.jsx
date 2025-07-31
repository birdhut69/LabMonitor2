import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  TextField,
  Button,
  Typography,
  Alert,
  CircularProgress,
  InputAdornment,
  IconButton,
  Paper,
  Divider,
  Chip,
  useTheme,
} from '@mui/material';
import {
  Visibility,
  VisibilityOff,
  LockOutlined,
  Computer,
  School,
  Security,
  TrendingUp,
  Group,
} from '@mui/icons-material';
import { useAuth } from '../hooks/useAuth';

const LoginPage = () => {
  const theme = useTheme();
  const { login } = useAuth();
  const [formData, setFormData] = useState({
    username: '',
    password: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Auto-focus username field on mount
  useEffect(() => {
    const usernameField = document.getElementById('username-field');
    if (usernameField) {
      usernameField.focus();
    }
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (error) setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.username.trim() || !formData.password.trim()) {
      setError('Please fill in all fields');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const result = await login(formData.username, formData.password);
      
      if (result.success) {
        setSuccess('Login successful! Redirecting...');
        console.log('Login successful, waiting for redirect...');
        // Force redirect after a short delay
        setTimeout(() => {
          console.log('Manual redirect to /dashboard');
          window.location.href = '/dashboard';
        }, 1000);
      } else {
        setError(result.error || 'Login failed');
      }
    } catch (err) {
      setError('An unexpected error occurred');
      console.error('Login error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSubmit(e);
    }
  };

  const togglePasswordVisibility = () => {
    setShowPassword(!showPassword);
  };

  const isDark = theme.palette.mode === 'dark';

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: isDark 
          ? 'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 25%, #2a2a2a 50%, #1a1a1a 75%, #0a0a0a 100%)'
          : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        p: 2,
        position: 'relative',
        '&::before': isDark ? {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%), radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%)',
          pointerEvents: 'none',
        } : {},
      }}
    >
      <Box
        sx={{
          display: 'flex',
          flexDirection: { xs: 'column', md: 'row' },
          alignItems: 'center',
          justifyContent: 'center',
          gap: 4,
          maxWidth: 1200,
          width: '100%',
          position: 'relative',
          zIndex: 1,
        }}
      >
        {/* Left Side - Features */}
        <Paper
          elevation={isDark ? 16 : 24}
          sx={{
            p: 4,
            borderRadius: 4,
            background: isDark 
              ? 'rgba(26, 26, 26, 0.95)' 
              : 'rgba(255, 255, 255, 0.95)',
            backdropFilter: 'blur(20px)',
            border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
            display: { xs: 'none', md: 'flex' },
            flexDirection: 'column',
            gap: 3,
            maxWidth: 400,
            height: 'fit-content',
            transition: 'all 0.3s ease',
            '&:hover': {
              transform: 'translateY(-2px)',
              boxShadow: isDark ? 20 : 24,
            },
          }}
        >
          <Box sx={{ textAlign: 'center', mb: 2 }}>
            <Computer sx={{ 
              fontSize: 48, 
              color: isDark ? 'primary.light' : 'primary.main', 
              mb: 2,
              filter: isDark ? 'drop-shadow(0 0 8px rgba(25, 118, 210, 0.5))' : 'none',
            }} />
            <Typography variant="h4" sx={{ 
              fontWeight: 700, 
              color: isDark ? 'primary.light' : 'primary.main', 
              mb: 1,
              textShadow: isDark ? '0 0 10px rgba(25, 118, 210, 0.3)' : 'none',
            }}>
              LabMonitor
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Advanced Laboratory Management System
            </Typography>
          </Box>

          <Divider sx={{ 
            borderColor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.1)' 
          }} />

          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Security sx={{ 
                color: 'success.main', 
                fontSize: 28,
                filter: isDark ? 'drop-shadow(0 0 4px rgba(76, 175, 80, 0.5))' : 'none',
              }} />
              <Box>
                <Typography variant="h6" sx={{ fontWeight: 600 }}>
                  Secure Monitoring
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Real-time device monitoring with advanced security features
                </Typography>
              </Box>
            </Box>

            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Group sx={{ 
                color: 'info.main', 
                fontSize: 28,
                filter: isDark ? 'drop-shadow(0 0 4px rgba(33, 150, 243, 0.5))' : 'none',
              }} />
              <Box>
                <Typography variant="h6" sx={{ fontWeight: 600 }}>
                  Multi-Device Support
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Manage hundreds of devices across multiple laboratories
                </Typography>
              </Box>
            </Box>

            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <School sx={{ 
                color: 'warning.main', 
                fontSize: 28,
                filter: isDark ? 'drop-shadow(0 0 4px rgba(255, 152, 0, 0.5))' : 'none',
              }} />
              <Box>
                <Typography variant="h6" sx={{ fontWeight: 600 }}>
                  Exam Mode
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Advanced exam mode with comprehensive device restrictions
                </Typography>
              </Box>
            </Box>

            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <TrendingUp sx={{ 
                color: 'secondary.main', 
                fontSize: 28,
                filter: isDark ? 'drop-shadow(0 0 4px rgba(220, 0, 78, 0.5))' : 'none',
              }} />
              <Box>
                <Typography variant="h6" sx={{ fontWeight: 600 }}>
                  Analytics & Reports
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Detailed analytics and comprehensive reporting system
                </Typography>
              </Box>
            </Box>
          </Box>

          <Box sx={{ mt: 2 }}>
            <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center' }}>
              Trusted by educational institutions worldwide
            </Typography>
            <Box sx={{ display: 'flex', justifyContent: 'center', gap: 1, mt: 1 }}>
              <Chip 
                label="Windows" 
                size="small" 
                color="primary" 
                variant="outlined" 
                sx={{
                  borderColor: isDark ? 'primary.light' : 'primary.main',
                  color: isDark ? 'primary.light' : 'primary.main',
                }}
              />
              <Chip 
                label="macOS" 
                size="small" 
                color="primary" 
                variant="outlined"
                sx={{
                  borderColor: isDark ? 'primary.light' : 'primary.main',
                  color: isDark ? 'primary.light' : 'primary.main',
                }}
              />
              <Chip 
                label="Linux" 
                size="small" 
                color="primary" 
                variant="outlined"
                sx={{
                  borderColor: isDark ? 'primary.light' : 'primary.main',
                  color: isDark ? 'primary.light' : 'primary.main',
                }}
              />
            </Box>
          </Box>
        </Paper>

        {/* Right Side - Login Form */}
        <Card
          elevation={isDark ? 16 : 24}
          sx={{
            borderRadius: 4,
            background: isDark 
              ? 'rgba(26, 26, 26, 0.95)' 
              : 'rgba(255, 255, 255, 0.95)',
            backdropFilter: 'blur(20px)',
            border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
            minWidth: { xs: '100%', sm: 400 },
            maxWidth: 450,
            transition: 'all 0.3s ease',
            '&:hover': {
              transform: 'translateY(-2px)',
              boxShadow: isDark ? 20 : 24,
            },
          }}
        >
          <CardContent sx={{ p: 4 }}>
            {/* Mobile Header */}
            <Box sx={{ display: { xs: 'block', md: 'none' }, textAlign: 'center', mb: 3 }}>
              <Computer sx={{ 
                fontSize: 48, 
                color: isDark ? 'primary.light' : 'primary.main', 
                mb: 2,
                filter: isDark ? 'drop-shadow(0 0 8px rgba(25, 118, 210, 0.5))' : 'none',
              }} />
              <Typography variant="h4" sx={{ 
                fontWeight: 700, 
                color: isDark ? 'primary.light' : 'primary.main', 
                mb: 1,
                textShadow: isDark ? '0 0 10px rgba(25, 118, 210, 0.3)' : 'none',
              }}>
                LabMonitor
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Advanced Laboratory Management System
              </Typography>
            </Box>

            <Typography variant="h5" sx={{ 
              fontWeight: 700, 
              mb: 1, 
              textAlign: 'center',
              color: isDark ? 'primary.light' : 'primary.main',
            }}>
              Welcome Back
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', mb: 4 }}>
              Sign in to access your laboratory management dashboard
            </Typography>

            {/* Error/Success Messages */}
            {error && (
              <Alert severity="error" sx={{ 
                mb: 3, 
                borderRadius: 2,
                bgcolor: isDark ? 'rgba(244, 67, 54, 0.1)' : undefined,
                border: isDark ? '1px solid rgba(244, 67, 54, 0.3)' : undefined,
              }}>
                {error}
              </Alert>
            )}
            {success && (
              <Alert severity="success" sx={{ 
                mb: 3, 
                borderRadius: 2,
                bgcolor: isDark ? 'rgba(76, 175, 80, 0.1)' : undefined,
                border: isDark ? '1px solid rgba(76, 175, 80, 0.3)' : undefined,
              }}>
                {success}
              </Alert>
            )}

            {/* Login Form */}
            <Box component="form" onSubmit={handleSubmit} sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
              <TextField
                id="username-field"
                name="username"
                label="Username"
                type="text"
                value={formData.username}
                onChange={handleInputChange}
                onKeyPress={handleKeyPress}
                fullWidth
                required
                disabled={loading}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <LockOutlined color="action" />
                    </InputAdornment>
                  ),
                }}
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 2,
                    bgcolor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.02)',
                    '&:hover': {
                      bgcolor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.04)',
                    },
                    '&.Mui-focused': {
                      bgcolor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.06)',
                    },
                  },
                }}
              />

              <TextField
                name="password"
                label="Password"
                type={showPassword ? 'text' : 'password'}
                value={formData.password}
                onChange={handleInputChange}
                onKeyPress={handleKeyPress}
                fullWidth
                required
                disabled={loading}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <LockOutlined color="action" />
                    </InputAdornment>
                  ),
                  endAdornment: (
                    <InputAdornment position="end">
                      <IconButton
                        onClick={togglePasswordVisibility}
                        edge="end"
                        disabled={loading}
                      >
                        {showPassword ? <VisibilityOff /> : <Visibility />}
                      </IconButton>
                    </InputAdornment>
                  ),
                }}
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 2,
                    bgcolor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.02)',
                    '&:hover': {
                      bgcolor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.04)',
                    },
                    '&.Mui-focused': {
                      bgcolor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(0, 0, 0, 0.06)',
                    },
                  },
                }}
              />

              <Button
                type="submit"
                variant="contained"
                size="large"
                disabled={loading}
                sx={{
                  py: 1.5,
                  borderRadius: 2,
                  fontWeight: 600,
                  fontSize: '1.1rem',
                  textTransform: 'none',
                  boxShadow: isDark ? 8 : 3,
                  bgcolor: isDark ? 'primary.light' : 'primary.main',
                  color: isDark ? 'primary.dark' : 'white',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    boxShadow: isDark ? 12 : 6,
                    bgcolor: isDark ? 'primary.main' : 'primary.dark',
                    transform: 'translateY(-1px)',
                  },
                  '&:active': {
                    transform: 'translateY(0)',
                  },
                }}
              >
                {loading ? (
                  <CircularProgress size={24} color="inherit" />
                ) : (
                  'Sign In'
                )}
              </Button>
            </Box>

            {/* Demo Credentials */}
            <Box sx={{ 
              mt: 4, 
              p: 2, 
              bgcolor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'grey.50', 
              borderRadius: 2,
              border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
            }}>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1, fontWeight: 600 }}>
                Demo Credentials:
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.8rem' }}>
                <strong>Admin:</strong> admin / admin123
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.8rem' }}>
                <strong>Assistant:</strong> assistant / assistant123
              </Typography>
            </Box>

            {/* Footer */}
            <Box sx={{ mt: 3, textAlign: 'center' }}>
              <Typography variant="caption" color="text.secondary">
                © 2024 LabMonitor. All rights reserved.
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Box>
    </Box>
  );
};

export default LoginPage; 