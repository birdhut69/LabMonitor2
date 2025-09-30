import React, { useState, useRef, useEffect } from 'react';
import { Button, Box, Typography, Paper, Snackbar, Alert, CircularProgress } from '@mui/material';
import { ScreenShare, StopScreenShare, CheckCircle, Error as ErrorIcon } from '@mui/icons-material';

const BroadcastManager = () => {
  const [isBroadcasting, setIsBroadcasting] = useState(false);
  const [broadcastId, setBroadcastId] = useState('');
  const [error, setError] = useState('');
  const [viewerCount, setViewerCount] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  
  const peerConnectionRef = useRef(null);
  const localStreamRef = useRef(null);
  const wsRef = useRef(null);
  const broadcastIdRef = useRef('');

  // Generate a unique broadcast ID
  const generateBroadcastId = () => {
    return `broadcast_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  };

  // Initialize WebRTC connection
  const initWebRTC = async () => {
    try {
      // Create a new RTCPeerConnection
      const configuration = {
        iceServers: [
          { urls: 'stun:stun.l.google.com:19302' },
          // Add TURN servers here if needed for NAT traversal
        ]
      };

      const pc = new RTCPeerConnection(configuration);
      peerConnectionRef.current = pc;

      // Handle ICE candidates
      pc.onicecandidate = (event) => {
        if (event.candidate && wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify({
            type: 'candidate',
            candidate: event.candidate
          }));
        }
      };

      // Get screen share stream
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          cursor: 'always',
          displaySurface: 'browser',
          frameRate: { ideal: 30, max: 60 },
          width: { max: 1920 },
          height: { max: 1080 }
        },
        audio: false
      });

      localStreamRef.current = stream;

      // Add tracks to peer connection
      stream.getTracks().forEach(track => {
        pc.addTrack(track, stream);
      });

      // Handle track ended (user stops sharing)
      stream.getVideoTracks()[0].onended = () => {
        stopBroadcast();
      };

      // Create and send offer
      const offer = await pc.createOffer({
        offerToReceiveVideo: false,
        offerToReceiveAudio: false
      });
      
      await pc.setLocalDescription(offer);
      
      // Send offer via WebSocket
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'offer',
          sdp: pc.localDescription
        }));
      }

      return true;
    } catch (err) {
      console.error('WebRTC initialization error:', err);
      setError('Failed to initialize screen sharing. Please check permissions and try again.');
      return false;
    }
  };

  // Connect to WebSocket server
  const connectWebSocket = () => {
    return new Promise((resolve, reject) => {
      try {
        const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${wsProtocol}//${window.location.host}/webrtc`;
        
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
          const newBroadcastId = generateBroadcastId();
          broadcastIdRef.current = newBroadcastId;
          
          // Join as admin
          ws.send(JSON.stringify({
            type: 'join',
            role: 'admin',
            broadcastId: newBroadcastId
          }));
          
          setBroadcastId(newBroadcastId);
          resolve(ws);
        };

        ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            
            if (message.type === 'answer') {
              // Handle answer from viewer
              const answer = new RTCSessionDescription({
                type: 'answer',
                sdp: message.sdp
              });
              peerConnectionRef.current?.setRemoteDescription(answer);
            } 
            else if (message.type === 'candidate') {
              // Handle ICE candidate from viewer
              const candidate = new RTCIceCandidate(message.candidate);
              peerConnectionRef.current?.addIceCandidate(candidate);
            }
            else if (message.type === 'viewer_count') {
              setViewerCount(message.count);
            }
          } catch (err) {
            console.error('Error handling WebSocket message:', err);
          }
        };

        ws.onclose = () => {
          if (isBroadcasting) {
            setError('Connection to server lost. Please try again.');
            stopBroadcast();
          }
        };

        ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          setError('Failed to connect to server. Please try again.');
          reject(error);
        };
      } catch (err) {
        console.error('WebSocket connection error:', err);
        setError('Failed to connect to server. Please try again.');
        reject(err);
      }
    });
  };

  // Start broadcast
  const startBroadcast = async () => {
    try {
      setIsLoading(true);
      setError('');
      
      await connectWebSocket();
      const webrtcInitialized = await initWebRTC();
      
      if (webrtcInitialized) {
        setIsBroadcasting(true);
      }
    } catch (err) {
      console.error('Start broadcast error:', err);
      setError('Failed to start broadcast. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  // Stop broadcast
  const stopBroadcast = async () => {
    try {
      // Stop screen sharing
      if (localStreamRef.current) {
        localStreamRef.current.getTracks().forEach(track => track.stop());
        localStreamRef.current = null;
      }

      // Close peer connection
      if (peerConnectionRef.current) {
        peerConnectionRef.current.close();
        peerConnectionRef.current = null;
      }

      // Close WebSocket
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }

      // Reset state
      setBroadcastId('');
      setViewerCount(0);
      setIsBroadcasting(false);
      
    } catch (err) {
      console.error('Error stopping broadcast:', err);
      setError('Error stopping broadcast');
    }
  };

  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (isBroadcasting) {
        stopBroadcast();
      }
    };
  }, [isBroadcasting]);

  // Copy broadcast ID to clipboard
  const copyBroadcastId = () => {
    navigator.clipboard.writeText(broadcastId);
  };

  return (
    <Box sx={{ maxWidth: 800, mx: 'auto', p: 3 }}>
      <Paper elevation={3} sx={{ p: 3 }}>
        <Typography variant="h5" gutterBottom>
          Screen Broadcast Manager
        </Typography>
        
        {!isBroadcasting ? (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <ScreenShare sx={{ fontSize: 64, color: 'primary.main', mb: 2 }} />
            <Typography variant="body1" paragraph>
              Start a new screen broadcast to share your screen with all connected devices.
            </Typography>
            <Button
              variant="contained"
              color="primary"
              size="large"
              startIcon={isLoading ? <CircularProgress size={24} /> : <ScreenShare />}
              onClick={startBroadcast}
              disabled={isLoading}
            >
              {isLoading ? 'Preparing...' : 'Start Broadcast'}
            </Button>
          </Box>
        ) : (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <CheckCircle sx={{ fontSize: 64, color: 'success.main', mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              Broadcast is Live!
            </Typography>
            <Typography variant="body1" paragraph>
              Your screen is being broadcasted to {viewerCount} device{viewerCount !== 1 ? 's' : ''}.
            </Typography>
            
            <Box sx={{ mb: 3, p: 2, bgcolor: 'background.paper', borderRadius: 1 }}>
              <Typography variant="subtitle2" color="textSecondary" gutterBottom>
                Broadcast ID (click to copy):
              </Typography>
              <Typography 
                variant="body1" 
                onClick={copyBroadcastId}
                sx={{ 
                  fontFamily: 'monospace', 
                  p: 1, 
                  bgcolor: 'action.hover', 
                  borderRadius: 1,
                  cursor: 'pointer',
                  '&:hover': { bgcolor: 'action.selected' }
                }}
              >
                {broadcastId}
              </Typography>
            </Box>
            
            <Button
              variant="contained"
              color="error"
              startIcon={<StopScreenShare />}
              onClick={stopBroadcast}
            >
              Stop Broadcast
            </Button>
          </Box>
        )}
        
        {error && (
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
        )}
      </Paper>
    </Box>
  );
};

export default BroadcastManager;
