class BroadcastService {
  constructor() {
    this.baseUrl = '/api/screen-viewing/broadcast';
    this.wsConnections = new Map();
  }

  // Start a new broadcast
  async startBroadcast(quality = 70, interval = 2000) {
    try {
      const response = await fetch(`${this.baseUrl}/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          quality,
          interval
        })
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to start broadcast');
      }

      return await response.json();
    } catch (error) {
      console.error('Start broadcast error:', error);
      throw error;
    }
  }

  // Stop an active broadcast
  async stopBroadcast(broadcastId) {
    try {
      const response = await fetch(`${this.baseUrl}/stop`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          broadcastId
        })
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to stop broadcast');
      }

      return await response.json();
    } catch (error) {
      console.error('Stop broadcast error:', error);
      throw error;
    }
  }

  // Get broadcast status
  async getBroadcastStatus() {
    try {
      const response = await fetch(`${this.baseUrl}/status`);
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to get broadcast status');
      }

      return await response.json();
    } catch (error) {
      console.error('Get broadcast status error:', error);
      throw error;
    }
  }

  // Get specific broadcast details
  async getBroadcastDetails(broadcastId) {
    try {
      const response = await fetch(`${this.baseUrl}/${broadcastId}`);
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to get broadcast details');
      }

      return await response.json();
    } catch (error) {
      console.error('Get broadcast details error:', error);
      throw error;
    }
  }

  // Connect to broadcast WebSocket as admin
  connectAsAdmin(broadcastId, onMessage, onError, onClose) {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const host = window.location.host;
      const wsUrl = `${protocol}//${host}/ws?broadcastId=${broadcastId}&admin=true`;

      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('Admin broadcast WebSocket connected');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (onMessage) {
            onMessage(data);
          }
        } catch (error) {
          console.error('WebSocket message error:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('Admin broadcast WebSocket error:', error);
        if (onError) {
          onError(error);
        }
      };

      ws.onclose = () => {
        console.log('Admin broadcast WebSocket closed');
        this.wsConnections.delete(broadcastId);
        if (onClose) {
          onClose();
        }
      };

      this.wsConnections.set(broadcastId, ws);
      return ws;
    } catch (error) {
      console.error('Failed to connect as admin:', error);
      throw error;
    }
  }

  // Connect to broadcast WebSocket as client
  connectAsClient(broadcastId, onMessage, onError, onClose) {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const host = window.location.host;
      const wsUrl = `${protocol}//${host}/ws?broadcastId=${broadcastId}`;

      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('Client broadcast WebSocket connected');
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (onMessage) {
            onMessage(data);
          }
        } catch (error) {
          console.error('WebSocket message error:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('Client broadcast WebSocket error:', error);
        if (onError) {
          onError(error);
        }
      };

      ws.onclose = () => {
        console.log('Client broadcast WebSocket closed');
        this.wsConnections.delete(broadcastId);
        if (onClose) {
          onClose();
        }
      };

      this.wsConnections.set(broadcastId, ws);
      return ws;
    } catch (error) {
      console.error('Failed to connect as client:', error);
      throw error;
    }
  }

  // Send message to broadcast WebSocket
  sendMessage(broadcastId, message) {
    const ws = this.wsConnections.get(broadcastId);
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(message));
    } else {
      throw new Error('WebSocket connection not available');
    }
  }

  // Close WebSocket connection
  closeConnection(broadcastId) {
    const ws = this.wsConnections.get(broadcastId);
    if (ws) {
      ws.close();
      this.wsConnections.delete(broadcastId);
    }
  }

  // Close all WebSocket connections
  closeAllConnections() {
    for (const [broadcastId, ws] of this.wsConnections) {
      ws.close();
    }
    this.wsConnections.clear();
  }

  // Get active connections count
  getActiveConnectionsCount() {
    return this.wsConnections.size;
  }

  // Check if WebSocket is connected
  isConnected(broadcastId) {
    const ws = this.wsConnections.get(broadcastId);
    return ws && ws.readyState === WebSocket.OPEN;
  }
}

// Create singleton instance
const broadcastService = new BroadcastService();

export default broadcastService; 