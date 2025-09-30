import React, { useState, useEffect, useRef } from 'react';
import { Box, Typography, Button, Paper, CircularProgress, Snackbar, Alert } from '@mui/material';
import { VideocamOff, Refresh } from '@mui/icons-material';

const ScreenViewer = ({ broadcastId, onDisconnect }) => {
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [connectionStatus, setConnectionStatus] = useState('Connecting to broadcast...');
  
  const videoRef = useRef(null);
  const peerConnectionRef = useRef(null);
  const wsRef = useRef(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const reconnectDelay = 3000; // 3 seconds

  // Initialize WebRTC
  const initWebRTC = async () => {
    try {
      const configuration = {
        iceServers: [
          { urls: 'stun:stun.l.google.com:19302' },
          // Add TURN servers here if needed for NAT traversal
        ]
      };

      const pc = new RTCPeerConnection(configuration);
      peerConnectionRef.current = pc;

      // Handle incoming tracks
      pc.ontrack = (event) => {
        if (videoRef.current) {
          videoRef.current.srcObject = event.streams[0];
          setIsConnected(true);
          setIsLoading(false);
          setConnectionStatus('Connected to broadcast');
        }
      };

      // Handle ICE candidates
      pc.onicecandidate = (event) => {
        if (event.candidate && wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify({
            type: 'candidate',
            candidate: event.candidate
          }));
        }
      };

      // Handle connection state changes
      pc.onconnectionstatechange = () => {
        switch (pc.connectionState) {
          case 'connected':
            setConnectionStatus('Connected to broadcast');
            setIsConnected(true);
            setIsLoading(false);
            reconnectAttempts.current = 0; // Reset reconnect attempts on successful connection
            break;
          case 'disconnected':
          case 'failed':
            setConnectionStatus('Connection lost. Reconnecting...');
            setIsConnected(false);
            handleReconnect();
            break;
          case 'closed':
            setConnectionStatus('Connection closed');
            setIsConnected(false);
            break;
          default:
            setConnectionStatus(`Status: ${pc.connectionState}`);
        }
      };

      return pc;
    } catch (err) {
      console.error('WebRTC initialization error:', err);
      setError('Failed to initialize video. Please refresh and try again.');
      setIsLoading(false);
      return null;
    }
  };

  // Connect to WebSocket server
  const connectWebSocket = async () => {
    try {
      const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${wsProtocol}//${window.location.host}/webrtc`;
      
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = async () => {
        console.log('WebSocket connected');
        
        // Join the broadcast as a viewer
        ws.send(JSON.stringify({
          type: 'join',
          role: 'viewer',
          broadcastId: broadcastId
        }));

        // Initialize WebRTC
        const pc = await initWebRTC();
        if (!pc) return;

        // Create and send offer
        const offer = await pc.createOffer({
          offerToReceiveVideo: true,
          offerToReceiveAudio: false
        });
        
        await pc.setLocalDescription(offer);
        
        // Send offer to server
        ws.send(JSON.stringify({
          type: 'offer',
          sdp: pc.localDescription
        }));
      };

      ws.onmessage = async (event) => {
        try {
          const message = JSON.parse(event.data);
          
          if (message.type === 'answer' && peerConnectionRef.current) {
            // Handle answer from admin
            const answer = new RTCSessionDescription({
              type: 'answer',
              sdp: message.sdp
            });
            await peerConnectionRef.current.setRemoteDescription(answer);
          } 
          else if (message.type === 'candidate' && peerConnectionRef.current) {
            // Handle ICE candidate
            try {
              await peerConnectionRef.current.addIceCandidate(new RTCIceCandidate(message.candidate));
            } catch (err) {
              console.warn('Failed to add ICE candidate:', err);
            }
          }
          else if (message.type === 'broadcast_ended') {
            // Broadcast ended by admin
            setError('The broadcast has ended.');
            cleanup();
            if (onDisconnect) onDisconnect();
          }
        } catch (err) {
          console.error('Error handling WebSocket message:', err);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        if (isConnected) {
          setConnectionStatus('Connection lost. Reconnecting...');
          handleReconnect();
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setError('Connection error. Please check your network and try again.');
        setIsLoading(false);
      };
    } catch (err) {
      console.error('WebSocket connection error:', err);
      setError('Failed to connect to server. Please try again.');
      setIsLoading(false);
    }
  };

  // Handle reconnection
  const handleReconnect = () => {
    if (reconnectAttempts.current >= maxReconnectAttempts) {
      setError('Unable to reconnect. Please refresh the page to try again.');
      setIsLoading(false);
      return;
    }

    reconnectAttempts.current += 1;
    setConnectionStatus(`Connection lost. Reconnecting (${reconnectAttempts.current}/${maxReconnectAttempts})...`);
    
    setTimeout(() => {
      if (wsRef.current?.readyState !== WebSocket.OPEN) {
        cleanup();
        connectWebSocket();
      }
    }, reconnectDelay);
  };

  // Clean up resources
  const cleanup = () => {
    if (peerConnectionRef.current) {
      peerConnectionRef.current.close();
      peerConnectionRef.current = null;
    }
    
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
  };

  // Initialize connection
  useEffect(() => {
    setIsLoading(true);
    setConnectionStatus('Connecting to broadcast...');
    
    connectWebSocket();
    
    return () => {
      cleanup();
    };
  }, [broadcastId]);

  // Handle manual refresh
  const handleRefresh = () => {
    setIsLoading(true);
    setError('');
    reconnectAttempts.current = 0;
    cleanup();
    connectWebSocket();
  };

  return (
    <Box sx={{ width: '100%', maxWidth: '100%', height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Status bar */}
      <Box sx={{ 
        bgcolor: 'background.paper', 
        p: 1, 
        borderBottom: 1, 
        borderColor: 'divider',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <Typography variant="body2" color="textSecondary">
          {connectionStatus}
        </Typography>
        <Button 
          size="small" 
          startIcon={<Refresh />}
          onClick={handleRefresh}
          disabled={isLoading}
        >
          Refresh
        </Button>
      </Box>
      
      {/* Video container */}
      <Box 
        sx={{
          flex: 1,
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          bgcolor: 'black',
          position: 'relative',
          overflow: 'hidden'
        }}
      >
        {isLoading ? (
          <Box sx={{ textAlign: 'center', color: 'white' }}>
            <CircularProgress color="inherit" size={40} />
            <Typography variant="body1" sx={{ mt: 2 }}>
              {connectionStatus}
            </Typography>
          </Box>
        ) : error ? (
          <Box sx={{ textAlign: 'center', color: 'white', p: 3 }}>
            <VideocamOff sx={{ fontSize: 48, mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              {error}
            </Typography>
            <Button 
              variant="contained" 
              color="primary" 
              onClick={handleRefresh}
              startIcon={<Refresh />}
              sx={{ mt: 2 }}
            >
              Try Again
            </Button>
          </Box>
        ) : (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              backgroundColor: 'black'
            }}
          />
        )}
      </Box>
      
      {/* Error snackbar */}
      <Snackbar 
        open={!!error} 
        autoHideDuration={6000}
        onClose={() => setError('')}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert severity="error" sx={{ width: '100%' }}>
          {error}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default ScreenViewer;
