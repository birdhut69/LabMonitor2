import React, { useEffect, useRef, useState } from 'react';
import { Box, Typography, Alert, CircularProgress } from '@mui/material';
import { ScreenShare, Error } from '@mui/icons-material';

const AdminBroadcastCapture = ({ broadcastId, quality = 70, interval = 2000, onError }) => {
  const [isCapturing, setIsCapturing] = useState(false);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState({
    framesSent: 0,
    lastFrameTime: null,
    connectionStatus: 'disconnected'
  });

  const wsRef = useRef(null);
  const canvasRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const intervalRef = useRef(null);
  const statsRef = useRef(null);

  useEffect(() => {
    if (broadcastId) {
      startCapture();
    } else {
      stopCapture();
    }

    return () => {
      stopCapture();
    };
  }, [broadcastId, quality, interval]);

  const startCapture = async () => {
    try {
      setError(null);
      setIsCapturing(true);

      // Get screen capture stream
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          mediaSource: 'screen',
          width: { ideal: 1920 },
          height: { ideal: 1080 },
          frameRate: { ideal: 30 }
        },
        audio: false
      });

      streamRef.current = stream;

      // Setup video element
      const video = videoRef.current;
      video.srcObject = stream;
      video.onloadedmetadata = () => {
        video.play();
        setupCanvas();
        connectWebSocket();
      };

    } catch (err) {
      console.error('Failed to start screen capture:', err);
      setError('Failed to start screen capture. Please allow screen sharing permissions.');
      setIsCapturing(false);
      if (onError) onError(err);
    }
  };

  const setupCanvas = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');

    // Set canvas size to match video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Start capture loop
    intervalRef.current = setInterval(() => {
      if (video.readyState === video.HAVE_ENOUGH_DATA && wsRef.current?.readyState === WebSocket.OPEN) {
        captureFrame(ctx, video);
      }
    }, interval);
  };

  const captureFrame = (ctx, video) => {
    try {
      // Draw video frame to canvas
      ctx.drawImage(video, 0, 0, canvasRef.current.width, canvasRef.current.height);

      // Convert to base64 with specified quality
      const dataUrl = canvasRef.current.toDataURL('image/jpeg', quality / 100);
      const base64Data = dataUrl.split(',')[1];

      // Send to WebSocket
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'admin_screenshot',
          data: base64Data,
          timestamp: Date.now()
        }));

        // Update stats
        setStats(prev => ({
          ...prev,
          framesSent: prev.framesSent + 1,
          lastFrameTime: new Date().toISOString()
        }));
      }
    } catch (err) {
      console.error('Frame capture error:', err);
    }
  };

  const connectWebSocket = () => {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const host = window.location.host;
      const wsUrl = `${protocol}//${host}/ws?broadcastId=${broadcastId}&admin=true`;

      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('Admin broadcast WebSocket connected');
        setStats(prev => ({ ...prev, connectionStatus: 'connected' }));
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'device_ready') {
            console.log(`Device ${data.deviceId} ready for broadcast`);
          }
        } catch (err) {
          console.error('WebSocket message error:', err);
        }
      };

      ws.onerror = (error) => {
        console.error('Admin broadcast WebSocket error:', error);
        setStats(prev => ({ ...prev, connectionStatus: 'error' }));
        setError('WebSocket connection error');
      };

      ws.onclose = () => {
        console.log('Admin broadcast WebSocket closed');
        setStats(prev => ({ ...prev, connectionStatus: 'disconnected' }));
      };

      wsRef.current = ws;

    } catch (err) {
      console.error('Failed to connect WebSocket:', err);
      setError('Failed to connect to broadcast server');
    }
  };

  const stopCapture = () => {
    setIsCapturing(false);

    // Stop interval
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }

    // Close WebSocket
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    // Stop stream
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }

    // Reset stats
    setStats({
      framesSent: 0,
      lastFrameTime: null,
      connectionStatus: 'disconnected'
    });
  };

  return (
    <Box sx={{ position: 'relative', minHeight: 200 }}>
      {/* Hidden video and canvas elements */}
      <video
        ref={videoRef}
        style={{ display: 'none' }}
        autoPlay
        muted
        playsInline
      />
      <canvas
        ref={canvasRef}
        style={{ display: 'none' }}
      />

      {/* Status display */}
      {isCapturing ? (
        <Box sx={{ textAlign: 'center', py: 4 }}>
          <CircularProgress size={60} sx={{ mb: 2 }} />
          <Typography variant="h6" gutterBottom>
            <ScreenShare /> Broadcasting Your Screen
          </Typography>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Connection: {stats.connectionStatus}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Frames sent: {stats.framesSent} | Quality: {quality}% | Interval: {interval}ms
          </Typography>
        </Box>
      ) : (
        <Box sx={{ textAlign: 'center', py: 4 }}>
          <Typography variant="body1" color="text.secondary">
            Screen capture not active
          </Typography>
        </Box>
      )}

      {/* Error display */}
      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          <Error /> {error}
        </Alert>
      )}
    </Box>
  );
};

export default AdminBroadcastCapture; 