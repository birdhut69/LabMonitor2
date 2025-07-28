import React, { useState, useEffect } from 'react';
import { Box, Typography, Button, CircularProgress } from '@mui/material';

function TestActivityLog() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const testDeviceId = '68835899b1bd6faf7eaae88d'; // Use the device ID we know has logs

  const fetchLogs = async () => {
    setLoading(true);
    setError(null);
    try {
      console.log('Testing logs fetch for device:', testDeviceId);
      const response = await fetch(`/api/logs?deviceId=${testDeviceId}&limit=10`);
      console.log('Response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('Logs data received:', data);
      setLogs(data);
    } catch (err) {
      console.error('Error fetching logs:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  return (
    <Box sx={{ p: 3, maxWidth: 800, mx: 'auto' }}>
      <Typography variant="h4" sx={{ mb: 3 }}>
        Activity Log Test
      </Typography>
      
      <Button 
        variant="contained" 
        onClick={fetchLogs}
        disabled={loading}
        sx={{ mb: 3 }}
      >
        {loading ? 'Loading...' : 'Refresh Logs'}
      </Button>

      {error && (
        <Typography color="error" sx={{ mb: 2 }}>
          Error: {error}
        </Typography>
      )}

      {loading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
          <CircularProgress />
        </Box>
      ) : logs.length === 0 ? (
        <Typography color="text.secondary">
          No logs found for device: {testDeviceId}
        </Typography>
      ) : (
        <Box>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Found {logs.length} logs:
          </Typography>
          {logs.map((log, index) => (
            <Box 
              key={log._id || index} 
              sx={{ 
                p: 2, 
                mb: 1, 
                border: '1px solid #ddd', 
                borderRadius: 1,
                bgcolor: 'background.paper'
              }}
            >
              <Typography variant="body1" sx={{ fontWeight: 'bold' }}>
                {log.type}: {log.message}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {new Date(log.timestamp).toLocaleString()}
              </Typography>
            </Box>
          ))}
        </Box>
      )}
    </Box>
  );
}

export default TestActivityLog; 