const WebSocket = require('ws');
const { v4: uuidv4 } = require('uuid');

class WebRTCSignalingServer {
  constructor(server) {
    this.wss = new WebSocket.Server({ 
      server, 
      path: '/webrtc',
      clientTracking: true,
      perMessageDeflate: {
        zlibDeflateOptions: {
          // See zlib defaults.
          chunkSize: 1024,
          memLevel: 7,
          level: 3
        },
        zlibInflateOptions: {
          chunkSize: 10 * 1024
        },
        // Other options settable:
        clientNoContextTakeover: true, // Defaults to negotiated value.
        serverNoContextTakeover: true, // Defaults to negotiated value.
        serverMaxWindowBits: 10, // Defaults to negotiated value.
        // Below options specified as default values.
        concurrencyLimit: 10, // Limits zlib concurrency for performance
        threshold: 1024 // Size (in bytes) below which messages should not be compressed
      }
    });
    
    // broadcastId -> { admin: ws, adminId: string, viewers: Map<ws, {id: string, lastPing: number}> }
    this.broadcastRooms = new Map(); 
    
    // Keep track of all connections for cleanup
    this.connections = new Map(); // ws -> { role: string, broadcastId: string, lastPing: number }
    
    // Setup ping/pong for connection health
    this.HEARTBEAT_INTERVAL = 30000; // 30 seconds
    this.HEARTBEAT_TIMEOUT = 10000; // 10 seconds
    
    this.setupWebSocket();
    this.setupCleanupInterval();
    
    console.log('🔌 WebRTC Signaling Server started');
  }

  setupWebSocket() {
    this.wss.on('connection', (ws, req) => {
      try {
        const url = new URL(req.url, `http://${req.headers.host}`);
        const broadcastId = url.searchParams.get('broadcastId');
        const role = url.searchParams.get('role');
        const clientId = uuidv4();
        
        if (!broadcastId) {
          ws.close(4000, 'Missing broadcastId');
          return;
        }
        
        if (role !== 'admin' && role !== 'viewer') {
          ws.close(4002, 'Invalid role. Must be "admin" or "viewer"');
          return;
        }
        
        const isAdmin = role === 'admin';
        
        // Initialize room if it doesn't exist
        if (!this.broadcastRooms.has(broadcastId)) {
          this.broadcastRooms.set(broadcastId, {
            admin: null,
            adminId: null,
            viewers: new Map(), // ws -> {id: string, lastPing: number}
            created: Date.now()
          });
        }

        const room = this.broadcastRooms.get(broadcastId);
        
        // Check for duplicate admin connection
        if (isAdmin) {
          if (room.admin) {
            ws.close(4001, 'Admin already connected');
            return;
          }
          room.admin = ws;
          room.adminId = clientId;
          console.log(`👤 Admin (${clientId}) connected to broadcast ${broadcastId}`);
        } else {
          // Limit number of viewers (optional)
          if (room.viewers.size >= 100) {
            ws.close(4003, 'Maximum number of viewers reached');
            return;
          }
          
          room.viewers.set(ws, { 
            id: clientId, 
            lastPing: Date.now() 
          });
          
          console.log(`👥 Viewer (${clientId}) connected to broadcast ${broadcastId}. Total viewers: ${room.viewers.size}`);
        }
        
        // Store connection info
        this.connections.set(ws, { 
          role,
          broadcastId,
          clientId,
          lastPing: Date.now()
        });
        
        // Send welcome message with client ID
        ws.send(JSON.stringify({
          type: 'welcome',
          clientId,
          role,
          broadcastId,
          timestamp: Date.now()
        }));
        
        // Notify admin about new viewer (if not the admin themselves)
        if (!isAdmin && room.admin?.readyState === WebSocket.OPEN) {
          room.admin.send(JSON.stringify({
            type: 'viewer_connected',
            viewerId: clientId,
            viewerCount: room.viewers.size,
            timestamp: Date.now()
          }));
        }
        
        // Update viewer count for admin
        if (!isAdmin && room.admin?.readyState === WebSocket.OPEN) {
          this.updateViewerCount(broadcastId);
        }

        // Handle messages
        ws.on('message', (message) => {
          try {
            // Update last ping time
            if (this.connections.has(ws)) {
              this.connections.get(ws).lastPing = Date.now();
            }
            
            // Handle ping/pong
            if (message.toString() === 'ping') {
              if (ws.readyState === WebSocket.OPEN) {
                ws.send('pong');
              }
              return;
            }
            
            // Handle JSON messages
            const data = JSON.parse(message);
            this.handleMessage(ws, broadcastId, isAdmin, data);
          } catch (error) {
            console.error('Error processing message:', error);
          }
        });
        
        // Handle disconnection
        ws.on('close', (code, reason) => {
          console.log(`Client ${clientId} (${role}) disconnected. Code: ${code}, Reason: ${reason}`);
          this.handleDisconnect(ws, broadcastId, isAdmin);
        });
        
        // Handle errors
        ws.on('error', (error) => {
          console.error(`WebSocket error for client ${clientId}:`, error);
          this.handleDisconnect(ws, broadcastId, isAdmin);
        });
        
        // Start ping/pong for connection health
        this.setupPingPong(ws);
        
      } catch (error) {
        console.error('Error in WebSocket connection handler:', error);
        try {
          ws.close(1011, 'Internal server error');
        } catch (e) {
          // Ignore
        }
      }
    });
  }

  setupPingPong(ws) {
    if (!ws || !this.connections.has(ws)) return;
    
    const pingInterval = setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) {
        try {
          ws.ping('ping');
          
          // Set a timeout to terminate the connection if pong is not received
          const connection = this.connections.get(ws);
          if (connection) {
            connection.pingTimeout = setTimeout(() => {
              console.log(`No pong received from ${connection.clientId}, terminating connection`);
              ws.terminate();
            }, this.HEARTBEAT_TIMEOUT);
          }
        } catch (error) {
          console.error('Error sending ping:', error);
          ws.terminate();
        }
      } else {
        clearInterval(pingInterval);
      }
    }, this.HEARTBEAT_INTERVAL);
    
    // Store the interval ID for cleanup
    const connection = this.connections.get(ws);
    if (connection) {
      connection.pingInterval = pingInterval;
    }
    
    // Handle pong messages
    ws.on('pong', () => {
      const connection = this.connections.get(ws);
      if (connection && connection.pingTimeout) {
        clearTimeout(connection.pingTimeout);
        connection.lastPing = Date.now();
      }
    });
  }
  
  setupCleanupInterval() {
    setInterval(() => {
      const now = Date.now();
      const staleConnections = [];
      
      // Find stale connections
      for (const [ws, data] of this.connections.entries()) {
        const timeSinceLastPing = now - data.lastPing;
        if (timeSinceLastPing > this.HEARTBEAT_INTERVAL + this.HEARTBEAT_TIMEOUT) {
          console.log(`Connection ${data.clientId} (${data.role}) is stale, will be removed`);
          staleConnections.push(ws);
        }
      }
      
      // Clean up stale connections
      for (const ws of staleConnections) {
        try {
          if (ws.readyState === WebSocket.OPEN) {
            ws.close(4001, 'Connection timeout');
          } else {
            this.handleDisconnect(ws, null, false);
          }
        } catch (error) {
          console.error('Error cleaning up stale connection:', error);
        }
      }
      
      // Clean up empty rooms
      for (const [broadcastId, room] of this.broadcastRooms.entries()) {
        const hasAdmin = room.admin && room.admin.readyState === WebSocket.OPEN;
        const hasViewers = Array.from(room.viewers.keys()).some(ws => ws.readyState === WebSocket.OPEN);
        
        if (!hasAdmin && !hasViewers) {
          console.log(`Cleaning up empty room: ${broadcastId}`);
          this.broadcastRooms.delete(broadcastId);
        }
      }
    }, 60000); // Check every minute
  }

  handleMessage(ws, broadcastId, isAdmin, data) {
    try {
      const room = this.broadcastRooms.get(broadcastId);
      if (!room) {
        console.warn(`Received message for non-existent room: ${broadcastId}`);
        return;
      }

      // Update last activity time
      if (this.connections.has(ws)) {
        this.connections.get(ws).lastActivity = Date.now();
      }

      // Route messages to appropriate handlers
      switch (data.type) {
        case 'offer':
          if (isAdmin) {
            this.handleOffer(room, data);
          } else {
            console.warn('Received offer from non-admin client');
          }
          break;
          
        case 'answer':
          if (!isAdmin) {
            this.handleAnswer(room, data);
          } else {
            console.warn('Received answer from admin client');
          }
          break;
          
        case 'candidate':
          this.handleCandidate(room, isAdmin, data);
          break;
          
        case 'get_viewer_count':
          if (isAdmin) {
            this.updateViewerCount(broadcastId);
          }
          break;
          
        case 'broadcast_ended':
          if (isAdmin) {
            this.handleBroadcastEnded(broadcastId);
          }
          break;
          
        default:
          console.warn(`Unknown message type: ${data.type}`);
      }
    } catch (error) {
      console.error('Error handling WebRTC message:', error);
    }
  }

  handleBroadcastEnded(broadcastId) {
    const room = this.broadcastRooms.get(broadcastId);
    if (!room) return;
    
    console.log(`Broadcast ${broadcastId} ended by admin`);
    
    // Notify all viewers
    this.notifyViewers(broadcastId, {
      type: 'broadcast_ended',
      message: 'The broadcast has ended.',
      timestamp: Date.now()
    });
    
    // Close all connections
    if (room.admin?.readyState === WebSocket.OPEN) {
      try {
        room.admin.close(1000, 'Broadcast ended by admin');
      } catch (error) {
        console.error('Error closing admin connection:', error);
      }
    }
    
    for (const [viewerWs] of room.viewers.entries()) {
      if (viewerWs.readyState === WebSocket.OPEN) {
        try {
          viewerWs.close(1000, 'Broadcast ended by admin');
        } catch (error) {
          console.error('Error closing viewer connection:', error);
        }
      }
    }
    
    // Clean up
    this.broadcastRooms.delete(broadcastId);
  }

  handleOffer(room, offer) {
    // Broadcast offer to all viewers
    room.viewers.forEach(viewer => {
      if (viewer.readyState === WebSocket.OPEN) {
        viewer.send(JSON.stringify({
          type: 'offer',
          sdp: offer.sdp
        }));
      }
    });
  }

  handleAnswer(room, answer) {
    // Send answer to admin
    if (room.admin?.readyState === WebSocket.OPEN) {
      room.admin.send(JSON.stringify({
        type: 'answer',
        sdp: answer.sdp
      }));
    }
  }

  handleCandidate(room, isAdmin, candidate) {
    // Forward ICE candidates
    if (isAdmin) {
      // Admin's candidate goes to all viewers
      room.viewers.forEach(viewer => {
        if (viewer.readyState === WebSocket.OPEN) {
          viewer.send(JSON.stringify({
            type: 'candidate',
            candidate: candidate.candidate
          }));
        }
      });
    } else if (room.admin?.readyState === WebSocket.OPEN) {
      // Viewer's candidate goes to admin
      room.admin.send(JSON.stringify({
        type: 'candidate',
        candidate: candidate.candidate
      }));
    }
  }

  handleDisconnect(ws, broadcastId, isAdmin) {
    const room = this.broadcastRooms.get(broadcastId);
    if (!room) return;

    if (isAdmin) {
      // If admin disconnects, notify all viewers and close the room
      this.notifyViewers(broadcastId, {
        type: 'broadcast_ended',
        message: 'The broadcast has ended.'
      });
      
      this.closeBroadcastRoom(broadcastId);
      console.log(`📢 Broadcast ${broadcastId} ended by admin`);
    } else {
      // Remove viewer
      room.viewers.delete(ws);
      this.updateViewerCount(broadcastId);
      console.log(`👤 Viewer disconnected from broadcast ${broadcastId}. Remaining viewers: ${room.viewers.size}`);
      
      // Clean up if no more viewers
      if (room.viewers.size === 0 && !room.admin) {
        this.broadcastRooms.delete(broadcastId);
      }
    }
  }
  
  // Notify all viewers in a room
  notifyViewers(broadcastId, message) {
    const room = this.broadcastRooms.get(broadcastId);
    if (!room) return;
    
    const messageStr = JSON.stringify(message);
    room.viewers.forEach(viewer => {
      if (viewer.readyState === WebSocket.OPEN) {
        viewer.send(messageStr);
      }
    });
  }
  
  // Update viewer count for all viewers
  updateViewerCount(broadcastId) {
    const room = this.broadcastRooms.get(broadcastId);
    if (!room) return;
    
    const count = room.viewers.size;
    const message = JSON.stringify({
      type: 'viewer_count',
      count
    });
    
    // Update admin
    if (room.admin?.readyState === WebSocket.OPEN) {
      room.admin.send(message);
    }
    
    // Update all viewers
    this.notifyViewers(broadcastId, {
      type: 'viewer_count',
      count
    });
  }

  closeBroadcastRoom(broadcastId) {
    const room = this.broadcastRooms.get(broadcastId);
    if (!room) return;

    // Close all connections
    if (room.admin?.readyState === WebSocket.OPEN) {
      room.admin.close(1000, 'Broadcast ended');
    }
    
    room.viewers.forEach(viewer => {
      if (viewer.readyState === WebSocket.OPEN) {
        viewer.close(1000, 'Broadcast ended');
      }
    });

    this.broadcastRooms.delete(broadcastId);
    console.log(`🧹 Cleaned up broadcast room ${broadcastId}`);
  }
}

module.exports = WebRTCSignalingServer;
