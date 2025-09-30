import React, { useState, useEffect, useRef } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  Slider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  Chip,
  Grid,
  Card,
  CardContent,
  IconButton,
  Tooltip,
  CircularProgress
} from '@mui/material';
import {
  PlayArrow,
  Stop,
  Settings,
  ScreenShare,
  Lock,
  LockOpen,
  Devices,
  Timer
} from '@mui/icons-material';
import AdminBroadcastCapture from './AdminBroadcastCapture';

const BroadcastModal = ({ open, onClose, onStartBroadcast, onStopBroadcast }) => {
  const [quality, setQuality] = useState(70);
  const [interval, setInterval] = useState(2000);
  const [isBroadcasting, setIsBroadcasting] = useState(false);
  const [broadcastId, setBroadcastId] = useState(null);
  const [deviceCount, setDeviceCount] = useState(0);
  const [connectedDevices, setConnectedDevices] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [broadcastStats, setBroadcastStats] = useState({
    startTime: null,
    duration: 0,
    activeConnections: 0
  });

  const intervalRef = useRef(null);
  const durationRef = useRef(null);

  // Fetch broadcast status on mount
  useEffect(() => {
    if (open) {
      fetchBroadcastStatus();
    }
  }, [open]);

  // Update duration timer
  useEffect(() => {
    if (isBroadcasting && broadcastStats.startTime) {
      durationRef.current = setInterval(() => {
        const now = Date.now();
        const start = new Date(broadcastStats.startTime).getTime();
        const duration = Math.floor((now - start) / 1000);
        setBroadcastStats(prev => ({ ...prev, duration }));
      }, 1000);
    } else {
      if (durationRef.current) {
        clearInterval(durationRef.current);
        durationRef.current = null;
      }
    }

    return () => {
      if (durationRef.current) {
        clearInterval(durationRef.current);
      }
    };
  }, [isBroadcasting, broadcastStats.startTime]);

  const fetchBroadcastStatus = async () => {
    try {
      const response = await fetch('/api/screen-viewing/broadcast/status');
      const data = await response.json();
      
      if (data.totalActive > 0) {
        const activeBroadcast = data.activeBroadcasts[0];
        setIsBroadcasting(true);
        setBroadcastId(activeBroadcast.id);
        setDeviceCount(activeBroadcast.deviceCount);
        setQuality(activeBroadcast.quality);
        setInterval(activeBroadcast.interval);
        setBroadcastStats({
          startTime: activeBroadcast.startTime,
          duration: Math.floor((Date.now() - new Date(activeBroadcast.startTime).getTime()) / 1000),
          activeConnections: activeBroadcast.deviceCount
        });
      } else {
        setIsBroadcasting(false);
        setBroadcastId(null);
        setDeviceCount(0);
        setBroadcastStats({
          startTime: null,
          duration: 0,
          activeConnections: 0
        });
      }
    } catch (error) {
      console.error('Failed to fetch broadcast status:', error);
      setError('Failed to fetch broadcast status');
    }
  };

  const handleStartBroadcast = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/screen-viewing/broadcast/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          quality,
          interval
        })
      });

      const data = await response.json();

      if (data.success) {
        setIsBroadcasting(true);
        setBroadcastId(data.broadcastId);
        setDeviceCount(data.deviceCount);
        setBroadcastStats({
          startTime: new Date().toISOString(),
          duration: 0,
          activeConnections: data.deviceCount
        });
        
        // Start polling for updates
        intervalRef.current = setInterval(fetchBroadcastStatus, 5000);
        
        if (onStartBroadcast) {
          onStartBroadcast(data);
        }
      } else {
        setError(data.error || 'Failed to start broadcast');
      }
    } catch (error) {
      console.error('Failed to start broadcast:', error);
      setError('Failed to start broadcast');
    } finally {
      setLoading(false);
    }
  };

  const handleStopBroadcast = async () => {
    if (!broadcastId) return;

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/screen-viewing/broadcast/stop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          broadcastId
        })
      });

      const data = await response.json();

      if (data.success) {
        setIsBroadcasting(false);
        setBroadcastId(null);
        setDeviceCount(0);
        setBroadcastStats({
          startTime: null,
          duration: 0,
          activeConnections: 0
        });
        
        // Stop polling
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
        
        if (onStopBroadcast) {
          onStopBroadcast(data);
        }
      } else {
        setError(data.error || 'Failed to stop broadcast');
      }
    } catch (error) {
      console.error('Failed to stop broadcast:', error);
      setError('Failed to stop broadcast');
    } finally {
      setLoading(false);
    }
  };

  const formatDuration = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const handleClose = () => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    if (durationRef.current) {
      clearInterval(durationRef.current);
    }
    onClose();
  };

  return (
    <Dialog 
      open={open} 
      onClose={handleClose}
      maxWidth="md"
      fullWidth
    >
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          <ScreenShare color="primary" />
          <Typography variant="h6">Screen Broadcasting</Typography>
          {isBroadcasting && (
            <Chip 
              label="LIVE" 
              color="error" 
              size="small" 
              icon={<PlayArrow />}
            />
          )}
        </Box>
      </DialogTitle>

      <DialogContent>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {isBroadcasting ? (
          // Broadcast active view
          <Box>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      <Timer /> Broadcast Duration
                    </Typography>
                    <Typography variant="h4" color="primary">
                      {formatDuration(broadcastStats.duration)}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      <Devices /> Connected Devices
                    </Typography>
                    <Typography variant="h4" color="secondary">
                      {deviceCount}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>

            <Box mt={3}>
              <Typography variant="body2" color="text.secondary">
                <Lock /> All student devices are locked and displaying your screen in full-screen mode.
                Students cannot interact with their devices until the broadcast ends.
              </Typography>
            </Box>

            {/* Admin screen capture component */}
            <Box mt={3}>
              <AdminBroadcastCapture
                broadcastId={broadcastId}
                quality={quality}
                interval={interval}
                onError={(err) => setError(err.message)}
              />
            </Box>
          </Box>
        ) : (
          // Broadcast settings view
          <Box>
            <Typography variant="body1" gutterBottom>
              Start broadcasting your screen to all connected student devices. 
              When active, all devices will be locked and display your screen in full-screen mode.
            </Typography>

            <Box mt={3}>
              <Typography gutterBottom>
                <Settings /> Broadcast Settings
              </Typography>
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Typography gutterBottom>Image Quality</Typography>
                  <Slider
                    value={quality}
                    onChange={(e, newValue) => setQuality(newValue)}
                    min={10}
                    max={100}
                    marks={[
                      { value: 10, label: 'Low' },
                      { value: 50, label: 'Medium' },
                      { value: 100, label: 'High' }
                    ]}
                    valueLabelDisplay="auto"
                  />
                  <Typography variant="body2" color="text.secondary">
                    {quality}% quality
                  </Typography>
                </Grid>

                <Grid item xs={12} md={6}>
                  <FormControl fullWidth>
                    <InputLabel>Update Interval</InputLabel>
                    <Select
                      value={interval}
                      onChange={(e) => setInterval(e.target.value)}
                      label="Update Interval"
                    >
                      <MenuItem value={1000}>1 second</MenuItem>
                      <MenuItem value={2000}>2 seconds</MenuItem>
                      <MenuItem value={3000}>3 seconds</MenuItem>
                      <MenuItem value={5000}>5 seconds</MenuItem>
                      <MenuItem value={10000}>10 seconds</MenuItem>
                    </Select>
                  </FormControl>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    Lower intervals provide smoother video but use more bandwidth
                  </Typography>
                </Grid>
              </Grid>
            </Box>

            <Box mt={3}>
              <Alert severity="info">
                <Typography variant="body2">
                  <strong>Security Notice:</strong> When broadcasting starts, all student devices will be:
                </Typography>
                <ul style={{ margin: '8px 0 0 0', paddingLeft: '20px' }}>
                  <li>Locked to prevent user interaction</li>
                  <li>Displaying your screen in full-screen mode</li>
                  <li>Unable to switch applications or use keyboard/mouse</li>
                </ul>
              </Alert>
            </Box>
          </Box>
        )}
      </DialogContent>

      <DialogActions>
        <Button onClick={handleClose} disabled={loading}>
          {isBroadcasting ? 'Close' : 'Cancel'}
        </Button>
        
        {isBroadcasting ? (
          <Button
            onClick={handleStopBroadcast}
            variant="contained"
            color="error"
            startIcon={loading ? <CircularProgress size={20} /> : <Stop />}
            disabled={loading}
          >
            Stop Broadcast
          </Button>
        ) : (
          <Button
            onClick={handleStartBroadcast}
            variant="contained"
            color="primary"
            startIcon={loading ? <CircularProgress size={20} /> : <PlayArrow />}
            disabled={loading}
          >
            Start Broadcast
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
};

export default BroadcastModal; 