import React, { useState } from 'react';
import { Box, Card, CardContent, Typography, TextField, Button, Avatar, Alert, Tabs, Tab } from '@mui/material';
import LockOutlinedIcon from '@mui/icons-material/LockOutlined';

function LoginPage({ onLogin }) {
  const [tab, setTab] = useState(0); // 0 = login, 1 = register
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('assistant');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      const res = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Login failed');
      localStorage.setItem('labmonitor_token', data.token);
      localStorage.setItem('labmonitor_role', data.role);
      localStorage.setItem('labmonitor_logged_in', 'true');
      onLogin();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      const res = await fetch('/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, role })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Registration failed');
      setSuccess('Registration successful! You can now log in.');
      setTab(0);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <Box sx={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', bgcolor: 'background.default' }}>
      <Card sx={{ maxWidth: 350, width: '100%', p: 2, boxShadow: 6 }}>
        <CardContent sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <Avatar sx={{ m: 1, bgcolor: 'primary.main' }}>
            <LockOutlinedIcon />
          </Avatar>
          <Typography variant="h5" sx={{ mb: 2, fontWeight: 700 }}>
            LabMonitor {tab === 0 ? 'Login' : 'Register'}
          </Typography>
          <Tabs value={tab} onChange={(_, v) => { setTab(v); setError(''); setSuccess(''); }} sx={{ mb: 2 }}>
            <Tab label="Login" />
            <Tab label="Register" />
          </Tabs>
          {tab === 0 ? (
            <form onSubmit={handleLogin} style={{ width: '100%' }}>
              <TextField label="Username" variant="outlined" margin="normal" fullWidth autoFocus value={username} onChange={e => setUsername(e.target.value)} />
              <TextField label="Password" type="password" variant="outlined" margin="normal" fullWidth value={password} onChange={e => setPassword(e.target.value)} />
              {error && <Alert severity="error" sx={{ mt: 1 }}>{error}</Alert>}
              {success && <Alert severity="success" sx={{ mt: 1 }}>{success}</Alert>}
              <Button type="submit" variant="contained" color="primary" fullWidth sx={{ mt: 2 }}>
                Login
              </Button>
              <Box sx={{ mt: 2, color: 'text.secondary', fontSize: 13 }}>
                <b>Demo:</b> Username: <b>admin</b> Password: <b>admin123</b>
              </Box>
            </form>
          ) : (
            <form onSubmit={handleRegister} style={{ width: '100%' }}>
              <TextField label="Username" variant="outlined" margin="normal" fullWidth autoFocus value={username} onChange={e => setUsername(e.target.value)} />
              <TextField label="Password" type="password" variant="outlined" margin="normal" fullWidth value={password} onChange={e => setPassword(e.target.value)} />
              <TextField label="Role" variant="outlined" margin="normal" fullWidth select value={role} onChange={e => setRole(e.target.value)} SelectProps={{ native: true }}>
                <option value="assistant">Lab Assistant</option>
                <option value="admin">Admin</option>
              </TextField>
              {error && <Alert severity="error" sx={{ mt: 1 }}>{error}</Alert>}
              {success && <Alert severity="success" sx={{ mt: 1 }}>{success}</Alert>}
              <Button type="submit" variant="contained" color="primary" fullWidth sx={{ mt: 2 }}>
                Register
              </Button>
            </form>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}

export default LoginPage; 