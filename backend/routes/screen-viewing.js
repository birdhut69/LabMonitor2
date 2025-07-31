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

module.exports = router; 