# LabMonitor Screen Broadcasting Feature

## Overview

The LabMonitor system now includes a comprehensive screen broadcasting feature that allows administrators (teachers) to broadcast their screen to all connected student devices in real-time. When broadcast mode is active, all student devices are locked and display the admin's screen in full-screen mode, preventing any user interaction until the broadcast ends.

## Features

### 🔒 **Device Locking**
- **Windows**: Disables Task Manager, Alt+Tab, and Windows key
- **macOS**: Disables Mission Control and Dashboard
- **Linux**: Disables Alt+Tab switching
- All devices become view-only during broadcast

### 📺 **Real-time Screen Sharing**
- WebSocket-based real-time transmission
- Configurable quality settings (10-100%)
- Adjustable update intervals (1-10 seconds)
- Cross-platform compatibility

### 🎛️ **Admin Controls**
- Start/stop broadcast from dashboard
- Quality and interval controls
- Real-time broadcast statistics
- Device connection monitoring

### 🔐 **Security Features**
- Secure WebSocket connections
- Device authentication
- Session management
- Automatic cleanup

## Architecture

### Backend Components

#### 1. Broadcast Routes (`backend/routes/screen-viewing.js`)
```javascript
// Start broadcast to all devices
POST /api/screen-viewing/broadcast/start
{
  "quality": 70,
  "interval": 2000
}

// Stop broadcast
POST /api/screen-viewing/broadcast/stop
{
  "broadcastId": "abc123..."
}

// Get broadcast status
GET /api/screen-viewing/broadcast/status

// Get broadcast details
GET /api/screen-viewing/broadcast/:broadcastId
```

#### 2. WebSocket Server (`backend/websocket-server.js`)
- Enhanced to handle broadcast sessions
- Separate admin and client connections
- Real-time screenshot broadcasting
- Device ready notifications

### Agent Components

#### 1. Broadcast Mode Functions (`agent/lab_agent.py`)
```python
# Start broadcast mode
def start_broadcast_mode(params):
    # Connect to WebSocket
    # Lock device
    # Start display loop

# Stop broadcast mode  
def stop_broadcast_mode(params):
    # Unlock device
    # Close connections
    # Restore normal operation

# Device locking functions
def lock_device():
    # Platform-specific locking

def unlock_device():
    # Platform-specific unlocking
```

#### 2. New Commands
- `start_broadcast_mode`: Initiates broadcast mode
- `stop_broadcast_mode`: Ends broadcast mode

### Frontend Components

#### 1. BroadcastModal (`frontend/src/components/BroadcastModal.jsx`)
- Main broadcast control interface
- Quality and interval settings
- Real-time statistics display
- Start/stop controls

#### 2. AdminBroadcastCapture (`frontend/src/components/AdminBroadcastCapture.jsx`)
- Screen capture using `getDisplayMedia()`
- Canvas-based frame processing
- WebSocket transmission
- Error handling

#### 3. BroadcastService (`frontend/src/services/broadcastService.js`)
- API communication
- WebSocket management
- Connection pooling
- Error handling

## Usage Guide

### For Administrators

#### Starting a Broadcast
1. Open the LabMonitor dashboard
2. Click the "Screen Broadcast" button in the quick actions
3. Configure quality and interval settings:
   - **Quality**: 10-100% (higher = better quality, more bandwidth)
   - **Interval**: 1-10 seconds (lower = smoother video, more bandwidth)
4. Click "Start Broadcast"
5. Allow screen sharing permissions when prompted

#### During Broadcast
- All student devices will be locked automatically
- Students see your screen in full-screen mode
- Monitor broadcast statistics in real-time
- Students cannot interact with their devices

#### Stopping a Broadcast
1. Click "Stop Broadcast" in the modal
2. All devices will be unlocked automatically
3. Students regain control of their devices

### For Students
- No action required
- Devices automatically enter broadcast mode
- Screen displays admin's content in full-screen
- All input is disabled until broadcast ends

## Technical Implementation

### WebSocket Protocol

#### Admin Connection
```
ws://host/ws?broadcastId=abc123&admin=true
```

#### Client Connection
```
ws://host/ws?broadcastId=abc123
```

#### Message Types
```javascript
// Admin sends screenshot
{
  "type": "admin_screenshot",
  "data": "base64_image_data",
  "timestamp": 1234567890
}

// Client ready notification
{
  "type": "device_ready", 
  "deviceId": "device_123",
  "timestamp": 1234567890
}

// Broadcast screenshot to clients
{
  "type": "broadcast_screenshot",
  "data": "base64_image_data", 
  "timestamp": 1234567890
}
```

### Device Locking Implementation

#### Windows
```python
# Disable Task Manager
subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '1', '/f'])

# Disable Alt+Tab
subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableAltTab', '/t', 'REG_DWORD', '/d', '1', '/f'])

# Disable Windows key
subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableWindowsKey', '/t', 'REG_DWORD', '/d', '1', '/f'])
```

#### macOS
```python
# Disable Mission Control
subprocess.run(['defaults', 'write', 'com.apple.dock', 'mcx-expose-disabled', '-bool', 'true'])

# Disable Dashboard
subprocess.run(['defaults', 'write', 'com.apple.dashboard', 'mcx-disabled', '-bool', 'true'])

# Restart Dock
subprocess.run(['killall', 'Dock'])
```

#### Linux
```python
# Window manager specific locking
# Implementation varies by desktop environment
```

### Screen Capture Process

1. **Admin Side**:
   - Request screen sharing permission
   - Capture frames using `getDisplayMedia()`
   - Process frames on canvas
   - Compress to JPEG with specified quality
   - Send via WebSocket

2. **Client Side**:
   - Receive base64 image data
   - Decode and display in full-screen
   - Update at specified interval

## Security Considerations

### Authentication
- WebSocket connections require valid session tokens
- Admin connections require special admin flag
- Device IDs are validated against database

### Data Protection
- Screenshots are transmitted in real-time only
- No persistent storage of broadcast content
- Automatic cleanup of temporary files

### Access Control
- Only administrators can initiate broadcasts
- Students cannot bypass device locks
- Session-based access control

## Performance Optimization

### Bandwidth Management
- Configurable quality settings
- Adjustable update intervals
- Efficient JPEG compression
- WebSocket connection pooling

### Resource Usage
- Minimal CPU usage on client devices
- Efficient memory management
- Automatic cleanup of resources
- Graceful error handling

## Troubleshooting

### Common Issues

#### Screen Sharing Permission Denied
- Ensure browser supports `getDisplayMedia()`
- Check browser permissions for screen sharing
- Try refreshing the page

#### Devices Not Locking
- Verify agent is running with admin privileges
- Check platform-specific locking commands
- Review agent logs for errors

#### Poor Video Quality
- Increase quality setting (10-100%)
- Decrease update interval (1-10 seconds)
- Check network bandwidth
- Verify WebSocket connection

#### Broadcast Not Starting
- Ensure devices are online
- Check backend server status
- Verify WebSocket server is running
- Review server logs for errors

### Debug Mode
Enable debug logging in agent configuration:
```json
{
  "LOG_LEVEL": "DEBUG"
}
```

## API Reference

### Broadcast Routes

#### Start Broadcast
```http
POST /api/screen-viewing/broadcast/start
Content-Type: application/json

{
  "quality": 70,
  "interval": 2000
}
```

**Response:**
```json
{
  "success": true,
  "broadcastId": "abc123...",
  "deviceCount": 15,
  "message": "Broadcast started to 15 devices"
}
```

#### Stop Broadcast
```http
POST /api/screen-viewing/broadcast/stop
Content-Type: application/json

{
  "broadcastId": "abc123..."
}
```

**Response:**
```json
{
  "success": true,
  "broadcastId": "abc123...",
  "deviceCount": 15,
  "message": "Broadcast stopped successfully"
}
```

#### Get Status
```http
GET /api/screen-viewing/broadcast/status
```

**Response:**
```json
{
  "activeBroadcasts": [
    {
      "id": "abc123...",
      "startTime": "2024-01-01T12:00:00Z",
      "deviceCount": 15,
      "quality": 70,
      "interval": 2000
    }
  ],
  "totalActive": 1
}
```

## Future Enhancements

### Planned Features
- **Audio Broadcasting**: Include system audio in broadcasts
- **Selective Broadcasting**: Target specific devices or groups
- **Recording**: Save broadcasts for later playback
- **Annotations**: Add drawing tools during broadcast
- **Chat**: Real-time messaging during broadcast
- **Multi-monitor Support**: Broadcast specific monitors

### Performance Improvements
- **Hardware Acceleration**: Use GPU for video processing
- **Adaptive Quality**: Automatically adjust based on network
- **Compression Algorithms**: Support for VP8/VP9/H.264
- **CDN Integration**: Use content delivery networks

## Support

For technical support or feature requests, please contact the development team or create an issue in the project repository.

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**Compatibility**: Windows 10+, macOS 10.14+, Linux (Ubuntu 18.04+) 