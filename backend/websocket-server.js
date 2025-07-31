const WebSocket = require('ws');
const http = require('http');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

class ScreenshotWebSocketServer {
  constructor(server) {
    this.wss = new WebSocket.Server({ server });
    this.activeSessions = new Map(); // deviceId -> { connections, lastScreenshot }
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
      
      // Extract device ID from query string
      const url = new URL(req.url, 'http://localhost');
      const deviceId = url.searchParams.get('deviceId');
      const sessionToken = url.searchParams.get('token');
      
      if (!deviceId || !sessionToken) {
        console.log('❌ Missing deviceId or token');
        ws.close(1008, 'Missing authentication');
        return;
      }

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
          this.handleMessage(deviceId, data, ws);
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
    });
  }

  validateSessionToken(deviceId, token) {
    // Simple token validation - in production, use proper JWT
    // For now, we'll use a simple hash-based token
    const expectedToken = crypto.createHash('sha256')
      .update(deviceId + (process.env.SESSION_SECRET || 'labmonitor-secret'))
      .digest('hex');
    
    return token === expectedToken;
  }

  handleMessage(deviceId, data, ws) {
    switch (data.type) {
      case 'screenshot':
        this.handleScreenshot(deviceId, data);
        break;
      case 'start_viewing':
        this.handleStartViewing(deviceId, ws);
        break;
      case 'stop_viewing':
        this.handleStopViewing(deviceId, ws);
        break;
      default:
        console.log(`❌ Unknown message type: ${data.type}`);
    }
  }

  handleScreenshot(deviceId, data) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return;

    try {
      // Decode base64 screenshot data
      const screenshotBuffer = Buffer.from(data.data, 'base64');
      
      // Save screenshot to file system
      const filename = `screenshot_${deviceId}_${Date.now()}.jpg`;
      const filepath = path.join(this.screenshotDir, filename);
      
      fs.writeFileSync(filepath, screenshotBuffer);
      
      // Update session with latest screenshot
      session.lastScreenshot = data.data;
      session.lastUpdate = Date.now();
      
      // Broadcast to all connected clients
      const message = JSON.stringify({
        type: 'screenshot',
        data: data.data,
        timestamp: session.lastUpdate,
        filename: filename
      });

      session.connections.forEach(client => {
        if (client.readyState === WebSocket.OPEN) {
          client.send(message);
        }
      });

      console.log(`📸 Screenshot received from ${deviceId}, broadcasted to ${session.connections.size} clients`);
      
    } catch (error) {
      console.error('❌ Error handling screenshot:', error);
    }
  }

  handleStartViewing(deviceId, ws) {
    console.log(`👁️  Started viewing device ${deviceId}`);
    ws.send(JSON.stringify({
      type: 'viewing_started',
      deviceId: deviceId,
      timestamp: Date.now()
    }));
  }

  handleStopViewing(deviceId, ws) {
    console.log(`👁️  Stopped viewing device ${deviceId}`);
    ws.send(JSON.stringify({
      type: 'viewing_stopped',
      deviceId: deviceId,
      timestamp: Date.now()
    }));
  }

  // Public method to get session info
  getSessionInfo(deviceId) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return null;
    
    return {
      activeConnections: session.connections.size,
      lastUpdate: session.lastUpdate,
      hasScreenshot: !!session.lastScreenshot
    };
  }

  // Public method to force stop viewing for a device
  stopViewing(deviceId) {
    const session = this.activeSessions.get(deviceId);
    if (!session) return;

    session.connections.forEach(client => {
      if (client.readyState === WebSocket.OPEN) {
        client.send(JSON.stringify({
          type: 'viewing_forced_stop',
          deviceId: deviceId,
          timestamp: Date.now()
        }));
      }
    });
  }

  // Public method to close the WebSocket server
  close() {
    console.log('🛑 Closing WebSocket server...');
    
    // Close all active connections
    this.activeSessions.forEach((session, deviceId) => {
      session.connections.forEach(client => {
        if (client.readyState === WebSocket.OPEN) {
          client.close(1000, 'Server shutdown');
        }
      });
    });
    
    // Clear active sessions
    this.activeSessions.clear();
    
    // Close the WebSocket server
    if (this.wss) {
      this.wss.close(() => {
        console.log('✅ WebSocket server closed');
      });
    }
  }
}

module.exports = ScreenshotWebSocketServer; 