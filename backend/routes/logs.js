const express = require('express');
const router = express.Router();
const Log = require('../models/Log');

// POST /api/logs - Create activity log
router.post('/', async (req, res) => {
  try {
    const { deviceId, type, message, details } = req.body;
    console.log('Creating log:', { deviceId, type, message });
    
    if (!deviceId || !type || !message) {
      console.log('Missing required fields:', { deviceId: !!deviceId, type: !!type, message: !!message });
      return res.status(400).json({ error: 'deviceId, type, and message are required' });
    }
    
    const log = await Log.create({
      deviceId,
      type,
      message,
      details: details || {},
      timestamp: new Date()
    });
    
    console.log('Log created successfully:', log._id);
    res.status(201).json(log);
  } catch (error) {
    console.error('Log creation error:', error);
    res.status(500).json({ error: 'Failed to create log', details: error.message });
  }
});

// GET /api/logs - Get all logs (for admin purposes)
router.get('/', async (req, res) => {
  try {
    const { deviceId, type, limit = 100 } = req.query;
    console.log('Fetching logs with params:', { deviceId, type, limit });
    
    let query = {};
    
    if (deviceId) query.deviceId = deviceId;
    if (type) query.type = type;
    
    const logs = await Log.find(query)
      .sort({ timestamp: -1 })
      .limit(parseInt(limit));
    
    console.log(`Found ${logs.length} logs for query:`, query);
    res.json(logs);
  } catch (error) {
    console.error('Log retrieval error:', error);
    res.status(500).json({ error: 'Failed to retrieve logs', details: error.message });
  }
});

module.exports = router; 