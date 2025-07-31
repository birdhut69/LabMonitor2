import React, { useState, useEffect, useRef } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  CircularProgress,
  Alert,
  IconButton,
  Chip,
  Slider,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import {
  Close as CloseIcon,
  PlayArrow as PlayIcon,
  Stop as StopIcon,
  Download as DownloadIcon,
  Settings as SettingsIcon,
  Refresh as RefreshIcon
} from '@mui/icons-material';

const ScreenViewingModal = ({ open, onClose, device }) => {
  const [isConnected, setIsConnected] = useState(false);
  const [isViewing, setIsViewing] = useState(false);
  const [screenshot, setScreenshot] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [sessionToken, setSessionToken] = useState(null);
  const [websocket, setWebsocket] = useState(null);
  const [interval, setInterval] = useState(2000);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  
  const canvasRef = useRef(null);
  const imageRef = useRef(null);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (websocket) {
        websocket.close();
      }
    };
  }, [websocket]);

  // Initialize session when modal opens
  useEffect(() => {
    if (open && device) {
      initializeSession();
    }
  }, [open, device]);

  const initializeSession = async () => {
    if (!device) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/screen-viewing/session/${device._id}`);
      const data = await response.json();
      
      if (data.success) {
        setSessionToken(data.sessionToken);
        setConnectionStatus('session_created');
        await connectWebSocket(data.sessionToken);
      } else {
        setError(data.error || 'Failed to create viewing session');
      }
    } catch (err) {
      setError('Failed to initialize session: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const connectWebSocket = async (token) => {
    if (!device || !token) return;

    try {
      // Use the backend URL for WebSocket connection
      const wsUrl = `ws://127.0.0.1:4000/ws?deviceId=${device._id}&token=${token}`;
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        setConnectionStatus('connected');
        setError(null);
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          handleWebSocketMessage(data);
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
        }
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        setIsViewing(false);
        setConnectionStatus('disconnected');
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setError('WebSocket connection failed');
        setConnectionStatus('error');
      };
      
      setWebsocket(ws);
      
    } catch (err) {
      setError('Failed to connect WebSocket: ' + err.message);
      setConnectionStatus('error');
    }
  };

  const handleWebSocketMessage = (data) => {
    switch (data.type) {
      case 'screenshot':
        setScreenshot(data.data);
        setLastUpdate(data.timestamp);
        break;
      case 'viewing_started':
        setIsViewing(true);
        break;
      case 'viewing_stopped':
        setIsViewing(false);
        break;
      case 'viewing_forced_stop':
        setIsViewing(false);
        setError('Screen viewing was stopped remotely');
        break;
      default:
        console.log('Unknown WebSocket message type:', data.type);
    }
  };

  const startViewing = async () => {
    if (!device || !isConnected) return;
    
    try {
      const response = await fetch(`/api/screen-viewing/start/${device._id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ interval })
      });
      
      const data = await response.json();
      
      if (data.success) {
        setIsViewing(true);
        setError(null);
      } else {
        setError(data.error || 'Failed to start viewing');
      }
    } catch (err) {
      setError('Failed to start viewing: ' + err.message);
    }
  };

  const stopViewing = async () => {
    if (!device) return;
    
    try {
      const response = await fetch(`/api/screen-viewing/stop/${device._id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      
      const data = await response.json();
      
      if (data.success) {
        setIsViewing(false);
      } else {
        setError(data.error || 'Failed to stop viewing');
      }
    } catch (err) {
      setError('Failed to stop viewing: ' + err.message);
    }
  };

  const downloadScreenshot = () => {
    if (!screenshot) return;
    
    const link = document.createElement('a');
    link.href = `data:image/jpeg;base64,${screenshot}`;
    link.download = `screenshot_${device?.name || 'device'}_${Date.now()}.jpg`;
    link.click();
  };

  const getConnectionStatusColor = () => {
    switch (connectionStatus) {
      case 'connected': return 'success';
      case 'session_created': return 'info';
      case 'error': return 'error';
      default: return 'default';
    }
  };

  const getConnectionStatusText = () => {
    switch (connectionStatus) {
      case 'connected': return 'Connected';
      case 'session_created': return 'Session Ready';
      case 'error': return 'Connection Error';
      default: return 'Disconnected';
    }
  };

  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      maxWidth="lg"
      fullWidth
      PaperProps={{
        sx: {
          minHeight: '80vh',
          maxHeight: '90vh'
        }
      }}
    >
      <DialogTitle sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Typography variant="h6">
            👁️ View Screen - {device?.name || 'Device'}
          </Typography>
          <Chip 
            label={getConnectionStatusText()}
            color={getConnectionStatusColor()}
            size="small"
          />
          {isViewing && (
            <Chip 
              label="Live Viewing"
              color="success"
              size="small"
              icon={<PlayIcon />}
            />
          )}
        </Box>
        <IconButton onClick={onClose}>
          <CloseIcon />
        </IconButton>
      </DialogTitle>

      <DialogContent sx={{ p: 0, display: 'flex', flexDirection: 'column' }}>
        {error && (
          <Alert severity="error" sx={{ m: 2 }}>
            {error}
          </Alert>
        )}

        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', p: 4 }}>
            <CircularProgress />
            <Typography sx={{ ml: 2 }}>Initializing session...</Typography>
          </Box>
        )}

        {!loading && (
          <>
            {/* Controls */}
            <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider', display: 'flex', gap: 2, alignItems: 'center' }}>
              <Button
                variant="contained"
                color="success"
                startIcon={<PlayIcon />}
                onClick={startViewing}
                disabled={!isConnected || isViewing}
              >
                Start Viewing
              </Button>
              
              <Button
                variant="contained"
                color="error"
                startIcon={<StopIcon />}
                onClick={stopViewing}
                disabled={!isViewing}
              >
                Stop Viewing
              </Button>
              
              <Button
                variant="outlined"
                startIcon={<DownloadIcon />}
                onClick={downloadScreenshot}
                disabled={!screenshot}
              >
                Download
              </Button>
              
              <Button
                variant="outlined"
                startIcon={<RefreshIcon />}
                onClick={initializeSession}
                disabled={loading}
              >
                Reconnect
              </Button>

              <Box sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 2 }}>
                <Typography variant="body2">Interval:</Typography>
                <FormControl size="small" sx={{ minWidth: 120 }}>
                  <Select
                    value={interval}
                    onChange={(e) => setInterval(e.target.value)}
                    disabled={isViewing}
                  >
                    <MenuItem value={1000}>1 second</MenuItem>
                    <MenuItem value={2000}>2 seconds</MenuItem>
                    <MenuItem value={3000}>3 seconds</MenuItem>
                    <MenuItem value={5000}>5 seconds</MenuItem>
                  </Select>
                </FormControl>
              </Box>
            </Box>

            {/* Screenshot Display */}
            <Box sx={{ flex: 1, display: 'flex', justifyContent: 'center', alignItems: 'center', p: 2, bgcolor: 'grey.100' }}>
              {screenshot ? (
                <Box sx={{ position: 'relative', maxWidth: '100%', maxHeight: '100%' }}>
                  <img
                    ref={imageRef}
                    src={`data:image/jpeg;base64,${screenshot}`}
                    alt="Device Screen"
                    style={{
                      maxWidth: '100%',
                      maxHeight: '70vh',
                      objectFit: 'contain',
                      border: '2px solid #ccc',
                      borderRadius: 8
                    }}
                  />
                  {lastUpdate && (
                    <Typography 
                      variant="caption" 
                      sx={{ 
                        position: 'absolute', 
                        bottom: 8, 
                        right: 8, 
                        bgcolor: 'rgba(0,0,0,0.7)', 
                        color: 'white', 
                        px: 1, 
                        py: 0.5, 
                        borderRadius: 1 
                      }}
                    >
                      Last update: {new Date(lastUpdate).toLocaleTimeString()}
                    </Typography>
                  )}
                </Box>
              ) : (
                <Box sx={{ textAlign: 'center', color: 'text.secondary' }}>
                  <Typography variant="h6" sx={{ mb: 2 }}>
                    {isViewing ? 'Waiting for screenshots...' : 'No screenshot available'}
                  </Typography>
                  <Typography variant="body2">
                    {isViewing 
                      ? 'Screenshots will appear here once the device starts sending them.'
                      : 'Click "Start Viewing" to begin receiving screenshots from this device.'
                    }
                  </Typography>
                </Box>
              )}
            </Box>
          </>
        )}
      </DialogContent>

      <DialogActions sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
        <Typography variant="body2" color="text.secondary">
          Device: {device?.name} | IP: {device?.ip} | Status: {device?.isOnline ? 'Online' : 'Offline'}
        </Typography>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default ScreenViewingModal; 