const express = require('express');
const router = express.Router();
const Device = require('../models/Device');
const Log = require('../models/Log');
const Command = require('../models/Command');

// POST /api/exam/toggle - Toggle exam mode ON/OFF for all devices
router.post('/toggle', async (req, res) => {
  const { enabled, examName = 'Exam Mode', instructor = 'Lab Assistant', course = 'General' } = req.body;
  
  try {
    // Get all devices
    const devices = await Device.find();
    
    if (devices.length === 0) {
      return res.status(400).json({ error: 'No devices found' });
    }

    const results = [];
    
    for (const device of devices) {
      try {
        if (enabled) {
          // TURN ON EXAM MODE - Apply all restrictions
          const cmd = await Command.create({
            deviceId: device._id,
            command: 'start_exam_mode',
            params: {
              examName,
              examCode: `EXAM-${Date.now()}`,
              settings: {
                blockInternet: true,
                blockUSB: true,
                blockPrinting: true,
                lockScreens: false,
                blockApplications: [],
                allowApplications: [],
                preventLogout: true,
                disableTaskManager: true,
                disableAltTab: true,
                monitorScreens: false,
                preventScreenshot: true,
                disableRightClick: true
              }
            }
          });

          // Update device exam mode status
          device.examMode = true;
          device.examName = examName;
          device.examStartTime = new Date();
          device.examSettings = {
            blockInternet: true,
            blockUSB: true,
            blockPrinting: true,
            preventLogout: true,
            disableTaskManager: true,
            disableAltTab: true,
            preventScreenshot: true,
            disableRightClick: true
          };
          await device.save();

          await Log.create({
            deviceId: device._id,
            type: 'exam_mode',
            message: `Exam Mode ENABLED: ${examName}`
          });

          results.push({ deviceId: device._id, success: true, command: cmd, action: 'enabled' });
        } else {
          // TURN OFF EXAM MODE - Remove all restrictions
          const cmd = await Command.create({
            deviceId: device._id,
            command: 'stop_exam_mode',
            params: { examName: 'Exam Mode' }
          });

          // Update device exam mode status
          device.examMode = false;
          device.examName = null;
          device.examStartTime = null;
          device.examSettings = {};
          await device.save();

          await Log.create({
            deviceId: device._id,
            type: 'exam_mode',
            message: `Exam Mode DISABLED`
          });

          results.push({ deviceId: device._id, success: true, command: cmd, action: 'disabled' });
        }
      } catch (error) {
        console.error(`Error toggling exam mode on device ${device._id}:`, error);
        results.push({ deviceId: device._id, success: false, error: error.message });
      }
    }

    const successCount = results.filter(r => r.success).length;
    const action = enabled ? 'enabled' : 'disabled';

    res.json({
      success: true,
      results,
      message: `Exam Mode ${action} on ${successCount}/${devices.length} devices`,
      examModeEnabled: enabled
    });
  } catch (error) {
    console.error('Toggle exam mode error:', error);
    res.status(500).json({ error: 'Failed to toggle exam mode' });
  }
});

// GET /api/exam/status - Get current exam mode status
router.get('/status', async (req, res) => {
  try {
    const devices = await Device.find();
    const examModeDevices = devices.filter(d => d.examMode);
    
    const status = {
      examModeEnabled: examModeDevices.length > 0,
      totalDevices: devices.length,
      examModeDevices: examModeDevices.length,
      examName: examModeDevices.length > 0 ? examModeDevices[0].examName : null,
      examStartTime: examModeDevices.length > 0 ? examModeDevices[0].examStartTime : null
    };

    res.json({ success: true, status });
  } catch (error) {
    console.error('Get exam status error:', error);
    res.status(500).json({ error: 'Failed to get exam status' });
  }
});

// GET /api/exam/statistics - Get exam statistics
router.get('/statistics', async (req, res) => {
  try {
    const devices = await Device.find();
    const examModeDevices = devices.filter(d => d.examMode);
    
    const stats = {
      totalDevices: devices.length,
      examModeDevices: examModeDevices.length,
      normalModeDevices: devices.length - examModeDevices.length,
      examModePercentage: devices.length > 0 ? Math.round((examModeDevices.length / devices.length) * 100) : 0
    };

    res.json({ success: true, stats });
  } catch (error) {
    console.error('Get exam statistics error:', error);
    res.status(500).json({ error: 'Failed to get exam statistics' });
  }
});

module.exports = router; 