const express = require('express');
const router = express.Router();
const crypto = require('crypto');
const Device = require('../models/Device');
const Log = require('../models/Log');

// GET /api/screen-viewing/session/:deviceId - Get session token for device
router.get('/session/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    
    // Check if device exists and is online
    const device = await Device.findById(deviceId);
    if (!device) {
      return res.status(404).json({ error: 'Device not found' });
    }

    // Check if device is online (within last 30 seconds)
    const now = Date.now();
    const lastSeen = new Date(device.lastSeen).getTime();
    const isOnline = (now - lastSeen) < 30000; // 30 seconds

    if (!isOnline) {
      return res.status(400).json({ error: 'Device is offline' });
    }

    // Generate session token
    const sessionToken = crypto.createHash('sha256')
      .update(deviceId + (process.env.SESSION_SECRET || 'labmonitor-secret'))
      .digest('hex');

    // Log the screen viewing session
    await Log.create({
      deviceId: deviceId,
      type: 'screen_viewing',
      message: 'Screen viewing session started',
      details: {
        action: 'start_viewing',
        sessionToken: sessionToken.substring(0, 16) + '...' // Log partial token for security
      }
    });

    res.json({
      success: true,
      sessionToken,
      deviceId,
      deviceName: device.name,
      websocketUrl: `ws://${req.get('host')}/ws?deviceId=${deviceId}&token=${sessionToken}`
    });

  } catch (error) {
    console.error('Screen viewing session error:', error);
    res.status(500).json({ error: 'Failed to create viewing session' });
  }
});

// POST /api/screen-viewing/start/:deviceId - Start screen viewing
router.post('/start/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const { interval = 2000 } = req.body; // Default 2 seconds

    // Validate interval (between 1-10 seconds)
    if (interval < 1000 || interval > 10000) {
      return res.status(400).json({ error: 'Interval must be between 1-10 seconds' });
    }

    // Check if device exists
    const device = await Device.findById(deviceId);
    if (!device) {
      return res.status(404).json({ error: 'Device not found' });
    }

    // Send start viewing command to device
    const Command = require('../models/Command');
    const cmd = await Command.create({
      deviceId: deviceId,
      command: 'start_screen_viewing',
      params: { interval }
    });

    await Log.create({
      deviceId: deviceId,
      type: 'command',
      message: `Start screen viewing (${interval}ms interval)`
    });

    res.json({
      success: true,
      command: cmd,
      message: 'Screen viewing started'
    });

  } catch (error) {
    console.error('Start screen viewing error:', error);
    res.status(500).json({ error: 'Failed to start screen viewing' });
  }
});

// POST /api/screen-viewing/stop/:deviceId - Stop screen viewing
router.post('/stop/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;

    // Check if device exists
    const device = await Device.findById(deviceId);
    if (!device) {
      return res.status(404).json({ error: 'Device not found' });
    }

    // Send stop viewing command to device
    const Command = require('../models/Command');
    const cmd = await Command.create({
      deviceId: deviceId,
      command: 'stop_screen_viewing',
      params: {}
    });

    await Log.create({
      deviceId: deviceId,
      type: 'command',
      message: 'Stop screen viewing'
    });

    // Force stop any active WebSocket sessions
    const screenshotWSS = req.app.locals.screenshotWSS;
    if (screenshotWSS) {
      screenshotWSS.stopViewing(deviceId);
    }

    res.json({
      success: true,
      command: cmd,
      message: 'Screen viewing stopped'
    });

  } catch (error) {
    console.error('Stop screen viewing error:', error);
    res.status(500).json({ error: 'Failed to stop screen viewing' });
  }
});

// GET /api/screen-viewing/status/:deviceId - Get viewing status
router.get('/status/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    
    const screenshotWSS = req.app.locals.screenshotWSS;
    if (!screenshotWSS) {
      return res.json({
        isViewing: false,
        activeConnections: 0,
        lastUpdate: null
      });
    }

    const sessionInfo = screenshotWSS.getSessionInfo(deviceId);
    
    res.json({
      isViewing: !!sessionInfo,
      activeConnections: sessionInfo?.activeConnections || 0,
      lastUpdate: sessionInfo?.lastUpdate || null,
      hasScreenshot: sessionInfo?.hasScreenshot || false
    });

  } catch (error) {
    console.error('Get viewing status error:', error);
    res.status(500).json({ error: 'Failed to get viewing status' });
  }
});

// GET /api/screen-viewing/screenshots/:deviceId - Get recent screenshots
router.get('/screenshots/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const { limit = 10 } = req.query;

    const fs = require('fs');
    const path = require('path');
    const screenshotDir = path.join(__dirname, '..', 'screenshots');
    
    if (!fs.existsSync(screenshotDir)) {
      return res.json({ screenshots: [] });
    }

    // Get screenshot files for this device
    const files = fs.readdirSync(screenshotDir)
      .filter(file => file.startsWith(`screenshot_${deviceId}_`))
      .sort((a, b) => {
        const timeA = parseInt(a.split('_')[2].split('.')[0]);
        const timeB = parseInt(b.split('_')[2].split('.')[0]);
        return timeB - timeA; // Sort by newest first
      })
      .slice(0, parseInt(limit));

    const screenshots = files.map(file => {
      const filepath = path.join(screenshotDir, file);
      const stats = fs.statSync(filepath);
      return {
        filename: file,
        timestamp: stats.mtime.getTime(),
        size: stats.size,
        url: `/api/screen-viewing/screenshot/${file}`
      };
    });

    res.json({ screenshots });

  } catch (error) {
    console.error('Get screenshots error:', error);
    res.status(500).json({ error: 'Failed to get screenshots' });
  }
});

// GET /api/screen-viewing/screenshot/:filename - Get specific screenshot
router.get('/screenshot/:filename', async (req, res) => {
  try {
    const { filename } = req.params;
    
    // Validate filename to prevent directory traversal
    if (!filename.match(/^screenshot_[a-f0-9]{24}_\d+\.(jpg|png)$/)) {
      return res.status(400).json({ error: 'Invalid filename' });
    }

    const fs = require('fs');
    const path = require('path');
    const filepath = path.join(__dirname, '..', 'screenshots', filename);
    
    if (!fs.existsSync(filepath)) {
      return res.status(404).json({ error: 'Screenshot not found' });
    }

    res.sendFile(filepath);

  } catch (error) {
    console.error('Get screenshot error:', error);
    res.status(500).json({ error: 'Failed to get screenshot' });
  }
});

// ============================================================================
// SCREEN BROADCASTING ROUTES
// ============================================================================

// POST /api/screen-viewing/broadcast/start - Start broadcasting admin screen to all devices
router.post('/broadcast/start', async (req, res) => {
  try {
    const { quality = 70, interval = 2000 } = req.body;

    // Validate parameters
    if (quality < 10 || quality > 100) {
      return res.status(400).json({ error: 'Quality must be between 10-100' });
    }
    if (interval < 1000 || interval > 10000) {
      return res.status(400).json({ error: 'Interval must be between 1-10 seconds' });
    }

    // Get all online devices
    const devices = await Device.find({
      lastSeen: { $gte: new Date(Date.now() - 30000) } // Online within 30 seconds
    });

    if (devices.length === 0) {
      return res.status(400).json({ error: 'No online devices found' });
    }

    // Create broadcast session
    const broadcastId = crypto.randomBytes(16).toString('hex');
    const broadcastSession = {
      id: broadcastId,
      startTime: new Date(),
      quality,
      interval,
      deviceIds: devices.map(d => d._id.toString()),
      status: 'active'
    };

    // Store broadcast session in app locals
    if (!req.app.locals.broadcastSessions) {
      req.app.locals.broadcastSessions = new Map();
    }
    req.app.locals.broadcastSessions.set(broadcastId, broadcastSession);

    // Send broadcast start command to all devices
    const Command = require('../models/Command');
    const commands = [];

    for (const device of devices) {
      const cmd = await Command.create({
        deviceId: device._id,
        command: 'start_broadcast_mode',
        params: {
          broadcastId,
          quality,
          interval,
          adminScreen: true
        }
      });
      commands.push(cmd);

      // Log the broadcast command
      await Log.create({
        deviceId: device._id,
        type: 'broadcast',
        message: 'Broadcast mode started',
        details: {
          action: 'start_broadcast',
          broadcastId,
          quality,
          interval
        }
      });
    }

    // Log admin broadcast start
    await Log.create({
      type: 'broadcast',
      message: `Admin broadcast started to ${devices.length} devices`,
      details: {
        action: 'admin_broadcast_start',
        broadcastId,
        deviceCount: devices.length,
        quality,
        interval
      }
    });

    res.json({
      success: true,
      broadcastId,
      deviceCount: devices.length,
      commands: commands.map(c => c._id),
      message: `Broadcast started to ${devices.length} devices`
    });

  } catch (error) {
    console.error('Start broadcast error:', error);
    res.status(500).json({ error: 'Failed to start broadcast' });
  }
});

// POST /api/screen-viewing/broadcast/stop - Stop broadcasting to all devices
router.post('/broadcast/stop', async (req, res) => {
  try {
    const { broadcastId } = req.body;

    if (!broadcastId) {
      return res.status(400).json({ error: 'Broadcast ID is required' });
    }

    // Get broadcast session
    const broadcastSessions = req.app.locals.broadcastSessions;
    if (!broadcastSessions || !broadcastSessions.has(broadcastId)) {
      return res.status(404).json({ error: 'Broadcast session not found' });
    }

    const session = broadcastSessions.get(broadcastId);
    if (session.status !== 'active') {
      return res.status(400).json({ error: 'Broadcast is not active' });
    }

    // Send broadcast stop command to all devices
    const Command = require('../models/Command');
    const commands = [];

    for (const deviceId of session.deviceIds) {
      const cmd = await Command.create({
        deviceId,
        command: 'stop_broadcast_mode',
        params: { broadcastId }
      });
      commands.push(cmd);

      // Log the broadcast stop command
      await Log.create({
        deviceId,
        type: 'broadcast',
        message: 'Broadcast mode stopped',
        details: {
          action: 'stop_broadcast',
          broadcastId
        }
      });
    }

    // Update session status
    session.status = 'stopped';
    session.endTime = new Date();
    broadcastSessions.set(broadcastId, session);

    // Log admin broadcast stop
    await Log.create({
      type: 'broadcast',
      message: `Admin broadcast stopped`,
      details: {
        action: 'admin_broadcast_stop',
        broadcastId,
        deviceCount: session.deviceIds.length,
        duration: session.endTime - session.startTime
      }
    });

    res.json({
      success: true,
      broadcastId,
      deviceCount: session.deviceIds.length,
      commands: commands.map(c => c._id),
      message: 'Broadcast stopped successfully'
    });

  } catch (error) {
    console.error('Stop broadcast error:', error);
    res.status(500).json({ error: 'Failed to stop broadcast' });
  }
});

// GET /api/screen-viewing/broadcast/status - Get broadcast status
router.get('/broadcast/status', async (req, res) => {
  try {
    const broadcastSessions = req.app.locals.broadcastSessions;
    
    if (!broadcastSessions || broadcastSessions.size === 0) {
      return res.json({
        activeBroadcasts: [],
        totalActive: 0
      });
    }

    const activeBroadcasts = [];
    for (const [broadcastId, session] of broadcastSessions) {
      if (session.status === 'active') {
        activeBroadcasts.push({
          id: broadcastId,
          startTime: session.startTime,
          deviceCount: session.deviceIds.length,
          quality: session.quality,
          interval: session.interval
        });
      }
    }

    res.json({
      activeBroadcasts,
      totalActive: activeBroadcasts.length
    });

  } catch (error) {
    console.error('Get broadcast status error:', error);
    res.status(500).json({ error: 'Failed to get broadcast status' });
  }
});

// GET /api/screen-viewing/broadcast/:broadcastId - Get specific broadcast details
router.get('/broadcast/:broadcastId', async (req, res) => {
  try {
    const { broadcastId } = req.params;
    
    const broadcastSessions = req.app.locals.broadcastSessions;
    if (!broadcastSessions || !broadcastSessions.has(broadcastId)) {
      return res.status(404).json({ error: 'Broadcast session not found' });
    }

    const session = broadcastSessions.get(broadcastId);
    
    // Get device details
    const devices = await Device.find({ _id: { $in: session.deviceIds } });
    
    res.json({
      id: broadcastId,
      startTime: session.startTime,
      endTime: session.endTime,
      status: session.status,
      quality: session.quality,
      interval: session.interval,
      deviceCount: session.deviceIds.length,
      devices: devices.map(d => ({
        id: d._id,
        name: d.name,
        ip: d.ip,
        status: d.status
      }))
    });

  } catch (error) {
    console.error('Get broadcast details error:', error);
    res.status(500).json({ error: 'Failed to get broadcast details' });
  }
});

module.exports = router; 