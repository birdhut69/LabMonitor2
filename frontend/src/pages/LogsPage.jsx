import React, { useState, useEffect } from 'react';
import { Box, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Select, MenuItem, Button, FormControl, InputLabel, Stack, TextField, Snackbar, Alert, IconButton } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import DownloadIcon from '@mui/icons-material/Download';

function friendlyTimeAgo(dateString) {
  if (!dateString) return 'never';
  const now = Date.now();
  const then = new Date(dateString).getTime();
  const diff = Math.floor((now - then) / 1000);
  if (diff < 10) return 'just now';
  if (diff < 60) return `${diff} seconds ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
  return new Date(dateString).toLocaleString();
}

function LogsPage() {
  const [logs, setLogs] = useState([]);
  const [devices, setDevices] = useState([]);
  const [pcFilter, setPcFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [search, setSearch] = useState('');
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMsg, setSnackbarMsg] = useState('');

  useEffect(() => {
    async function fetchDevices() {
      const res = await fetch('/api/devices');
      const data = await res.json();
      setDevices(data);
    }
    fetchDevices();
  }, []);

  useEffect(() => {
    async function fetchLogs() {
      const params = [];
      if (pcFilter) params.push(`deviceId=${pcFilter}`);
      if (typeFilter) params.push(`type=${typeFilter}`);
      if (search) params.push(`search=${encodeURIComponent(search)}`);
      const url = `/api/logs${params.length ? '?' + params.join('&') : ''}`;
      const res = await fetch(url);
      const data = await res.json();
      setLogs(data);
    }
    fetchLogs();
    
    // Auto-refresh logs every 10 seconds
    const interval = setInterval(fetchLogs, 10000);
    return () => clearInterval(interval);
  }, [pcFilter, typeFilter, search]);

  const handleExport = () => {
    const params = [];
    if (pcFilter) params.push(`deviceId=${pcFilter}`);
    if (typeFilter) params.push(`type=${typeFilter}`);
    if (search) params.push(`search=${encodeURIComponent(search)}`);
    const url = `/api/logs/export${params.length ? '?' + params.join('&') : ''}`;
    window.open(url, '_blank');
    setSnackbarMsg('Exporting filtered logs as CSV...');
    setSnackbarOpen(true);
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>Activity Logs</Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            variant="outlined"
            startIcon={<DownloadIcon />}
            onClick={handleExport}
            size="small"
          >
            Export Logs
          </Button>
          <IconButton 
            onClick={() => {
              setPcFilter('');
              setTypeFilter('');
              setSearch('');
            }}
            sx={{ bgcolor: 'primary.main', color: 'white', '&:hover': { bgcolor: 'primary.dark' } }}
          >
            <RefreshIcon />
          </IconButton>
        </Box>
      </Box>
      <Paper sx={{ p: 2, mb: 2 }}>
        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
          <FormControl sx={{ minWidth: 180 }} size="small">
            <InputLabel>Device</InputLabel>
            <Select value={pcFilter} label="Device" onChange={e => setPcFilter(e.target.value)}>
              <MenuItem value="">All</MenuItem>
              {devices.map(d => (
                <MenuItem key={d._id} value={d._id}>{d.name} ({d.ip})</MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl sx={{ minWidth: 120 }} size="small">
            <InputLabel>Type</InputLabel>
            <Select value={typeFilter} label="Type" onChange={e => setTypeFilter(e.target.value)}>
              <MenuItem value="">All</MenuItem>
              <MenuItem value="status">Status</MenuItem>
              <MenuItem value="command">Command</MenuItem>
              <MenuItem value="error">Error</MenuItem>
              <MenuItem value="exam_mode">Exam Mode</MenuItem>
              <MenuItem value="bulk_command">Bulk Command</MenuItem>
            </Select>
          </FormControl>
          <TextField label="Search Details" size="small" value={search} onChange={e => setSearch(e.target.value)} />
          <Button variant="outlined" onClick={handleExport}>Export CSV</Button>
        </Stack>
      </Paper>
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Time</TableCell>
              <TableCell>Device</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Details</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {logs.map(log => (
              <TableRow key={log._id} sx={log.type === 'error' ? { bgcolor: '#ffebee' } : log.type === 'exam_mode' ? { bgcolor: '#e8f5e8' } : {}}>
                <TableCell>{friendlyTimeAgo(log.timestamp)}</TableCell>
                <TableCell>
                  {(() => {
                    const device = devices.find(d => d._id === log.deviceId);
                    return device ? `${device.name} (${device.ip})` : `Device ${log.deviceId}`;
                  })()}
                </TableCell>
                <TableCell sx={log.type === 'error' ? { color: 'red', fontWeight: 700 } : log.type === 'exam_mode' ? { color: 'green', fontWeight: 700 } : {}}>
                  {log.type.charAt(0).toUpperCase() + log.type.slice(1)}
                </TableCell>
                <TableCell>{log.message}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
      <Snackbar open={snackbarOpen} autoHideDuration={3000} onClose={() => setSnackbarOpen(false)}>
        <Alert onClose={() => setSnackbarOpen(false)} severity="info" sx={{ width: '100%' }}>
          {snackbarMsg}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default LogsPage; 