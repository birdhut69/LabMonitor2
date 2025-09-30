const WebSocket = require('ws');
const http = require('http');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

class ScreenshotWebSocketServer {
  constructor(server) {
    this.wss = new WebSocket.Server({ server });
    this.activeSessions = new Map(); // deviceId -> { connections, lastScreenshot }
    this.broadcastSessions = new Map(); // broadcastId -> { connections, adminScreenshot, deviceIds }
    this.screenshotDir = path.join(__dirname, 'screenshots');
    
    // Ensure screenshot directory exists
    if (!fs.existsSync(this.screenshotDir)) {
      fs.mkdirSync(this.screenshotDir, { recursive: true });
    }
    
    this.setupWebSocket();
    console.log('🔌 Screenshot WebSocket Server started');
  }

  setupWebSocket() {
    this.wss.on('connection', (ws, req) => {
      console.log('📡 New WebSocket connection');
      
      // Extract parameters from query string
      const url = new URL(req.url, 'http://localhost');
      const deviceId = url.searchParams.get('deviceId');
      const sessionToken = url.searchParams.get('token');
      const broadcastId = url.searchParams.get('broadcastId');
      const isAdmin = url.searchParams.get('admin') === 'true';
      
      if (broadcastId) {
        // Broadcast connection
        this.handleBroadcastConnection(ws, broadcastId, isAdmin);
      } else if (deviceId && sessionToken) {
        // Regular device connection
        this.handleDeviceConnection(ws, deviceId, sessionToken);
      } else {
        console.log('❌ Missing required parameters');
        ws.close(1008, 'Missing authentication');
      }
    });
  }

  handleDeviceConnection(ws, deviceId, sessionToken) {
    // Validate session token (in production, use proper JWT validation)
    if (!this.validateSessionToken(deviceId, sessionToken)) {
      console.log('❌ Invalid session token');
      ws.close(1008, 'Invalid authentication');
      return;
    }

    // Add to active sessions
    if (!this.activeSessions.has(deviceId)) {
      this.activeSessions.set(deviceId, {
        connections: new Set(),
        lastScreenshot: null,
        lastUpdate: Date.now()
      });
    }

    const session = this.activeSessions.get(deviceId);
    session.connections.add(ws);
    
    console.log(`✅ Device ${deviceId} connected. Total connections: ${session.connections.size}`);

    // Send last screenshot if available
    if (session.lastScreenshot) {
      ws.send(JSON.stringify({
        type: 'screenshot',
        data: session.lastScreenshot,
        timestamp: session.lastUpdate
      }));
    }

    // Handle incoming messages
    ws.on('message', (message) => {
      try {
        const data = JSON.parse(message);
        this.handleDeviceMessage(deviceId, data, ws);
      } catch (error) {
        console.error('❌ Error parsing WebSocket message:', error);
      }
    });

    // Handle connection close
    ws.on('close', () => {
      session.connections.delete(ws);
      console.log(`📡 Device ${deviceId} disconnected. Remaining connections: ${session.connections.size}`);
      
      // Clean up session if no connections
      if (session.connections.size === 0) {
        this.activeSessions.delete(deviceId);
        console.log(`🧹 Cleaned up session for device ${deviceId}`);
      }
    });

    // Handle errors
    ws.on('error', (error) => {
      console.error('❌ WebSocket error:', error);
      session.connections.delete(ws);
    });
  }

  handleBroadcastConnection(ws, broadcastId, isAdmin) {
    // Add to broadcast sessions
    if (!this.broadcastSessions.has(broadcastId)) {
      this.broadcastSessions.set(broadcastId, {
        connections: new Set(),
        adminConnections: new Set(),
        lastScreenshot: null,
        lastUpdate: Date.now(),
        deviceIds: new Set()
      });
    }

    const session = this.broadcastSessions.get(broadcastId);
    
    if (isAdmin) {
      session.adminConnections.add(ws);
      console.log(`📺 Admin connected to broadcast ${broadcastId}`);
    } else {
      session.connections.add(ws);
      console.log(`📺 Client connected to broadcast ${broadcastId}. Total connections: ${session.connections.size}`);
    }

    // Send last screenshot if available
    if (session.lastScreenshot) {
      ws.send(JSON.stringify({
        type: 'broadcast_screenshot',
        data: session.lastScreenshot,
        timestamp: session.lastUpdate
      }));
    }

    // Handle incoming messages
    ws.on('message', (message) => {
      try {
        const data = JSON.parse(message);
        this.handleBroadcastMessage(broadcastId, data, ws, isAdmin);
      } catch (error) {
        console.error('❌ Error parsing broadcast message:', error);
      }
    });

    // Handle connection close
    ws.on('close', () => {
      if (isAdmin) {
        session.adminConnections.delete(ws);
        console.log(`📺 Admin disconnected from broadcast ${broadcastId}`);
      } else {
        session.connections.delete(ws);
        console.log(`📺 Client disconnected from broadcast ${broadcastId}. Remaining connections: ${session.connections.size}`);
      }
      
      // Clean up session if no connections
      if (session.connections.size === 0 && session.adminConnections.size === 0) {
        this.broadcastSessions.delete(broadcastId);
        console.log(`🧹 Cleaned up broadcast session ${broadcastId}`);
      }
    });

    // Handle errors
    ws.on('error', (error) => {
      console.error('❌ Broadcast WebSocket error:', error);
      if (isAdmin) {
        session.adminConnections.delete(ws);
      } else {
        session.connections.delete(ws);
      }
    });
  }

  handleDeviceMessage(deviceId, data, ws) {
    if (data.type === 'screenshot') {
      this.handleScreenshot(deviceId, data);
    } else if (data.type === 'start_viewing') {
      this.handleStartViewing(deviceId, ws);
    } else if (data.type === 'stop_viewing') {
      this.handleStopViewing(deviceId, ws);
    }
  }

  handleBroadcastMessage(broadcastId, data, ws, isAdmin) {
    if (data.type === 'admin_screenshot' && isAdmin) {
      this.handleAdminScreenshot(broadcastId, data);
    } else if (data.type === 'device_ready') {
      this.handleDeviceReady(broadcastId, data);
    }
  }

  handleAdminScreenshot(broadcastId, data) {
    const session = this.broadcastSessions.get(broadcastId);
    if (!session) return;

    session.lastScreenshot = data.data;
    session.lastUpdate = Date.now();

    // Broadcast to all client connections
    const message = JSON.stringify({
      type: 'broadcast_screenshot',
      data: data.data,
      timestamp: session.lastUpdate
    });

    for (const clientWs of session.connections) {
      if (clientWs.readyState === WebSocket.OPEN) {
        clientWs.send(message);
      }
    }

    console.log(`📺 Broadcast screenshot to ${session.connections.size} clients`);
  }

  handleDeviceReady(broadcastId, data) {
    const session = this.broadcastSessions.get(broadcastId);
    if (!session) return;

    const deviceId = data.deviceId;
    session.deviceIds.add(deviceId);

    // Notify admin that device is ready
    const message = JSON.stringify({
      type: 'device_ready',
      deviceId: deviceId,
      timestamp: Date.now()
    });

    for (const adminWs of session.adminConnections) {
      if (adminWs.readyState === WebSocket.OPEN) {
        adminWs.send(message);
      }
    }

    console.log(`📺 Device ${deviceId} ready for broadcast ${broadcastId}`);
  }

  validateSessionToken(deviceId, token) {
    // Simple token validation - in production, use proper JWT
    // For now, we'll use a simple hash-based token
    const expectedToken = crypto.createHash('sha256')
      .update(deviceId + (process.env.SESSION_SECRET || 'labmonitor-secret'))
      .digest('hex');
    
    return token === expectedToken;
  }

  handleScreenshot(deviceId, data) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return;

    session.lastScreenshot = data.data;
    session.lastUpdate = Date.now();

    // Broadcast to all connections for this device
    const message = JSON.stringify({
      type: 'screenshot',
      data: data.data,
      timestamp: session.lastUpdate
    });

    for (const ws of session.connections) {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(message);
      }
    }

    console.log(`📸 Screenshot updated for device ${deviceId}`);
  }

  handleStartViewing(deviceId, ws) {
    console.log(`👁️ Start viewing requested for device ${deviceId}`);
    // Additional logic for start viewing can be added here
  }

  handleStopViewing(deviceId, ws) {
    console.log(`👁️ Stop viewing requested for device ${deviceId}`);
    // Additional logic for stop viewing can be added here
  }

  getSessionInfo(deviceId) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return null;

    return {
      activeConnections: session.connections.size,
      lastUpdate: session.lastUpdate,
      hasScreenshot: !!session.lastScreenshot
    };
  }

  getBroadcastSessionInfo(broadcastId) {
    const session = this.broadcastSessions.get(broadcastId);
    if (!session) return null;

    return {
      activeConnections: session.connections.size,
      adminConnections: session.adminConnections.size,
      lastUpdate: session.lastUpdate,
      deviceCount: session.deviceIds.size,
      hasScreenshot: !!session.lastScreenshot
    };
  }

  stopViewing(deviceId) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return;

    // Close all connections for this device
    for (const ws of session.connections) {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close(1000, 'Viewing stopped');
      }
    }

    this.activeSessions.delete(deviceId);
    console.log(`👁️ Stopped viewing for device ${deviceId}`);
  }

  stopBroadcast(broadcastId) {
    const session = this.broadcastSessions.get(broadcastId);
    if (!session) return;

    // Close all connections for this broadcast
    for (const ws of session.connections) {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close(1000, 'Broadcast stopped');
      }
    }

    for (const ws of session.adminConnections) {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close(1000, 'Broadcast stopped');
      }
    }

    this.broadcastSessions.delete(broadcastId);
    console.log(`📺 Stopped broadcast ${broadcastId}`);
  }

  close() {
    // Close all WebSocket connections
    this.wss.clients.forEach(client => {
      client.close(1000, 'Server shutdown');
    });

    this.wss.close();
    console.log('🔌 Screenshot WebSocket Server closed');
  }
}

module.exports = ScreenshotWebSocketServer; 