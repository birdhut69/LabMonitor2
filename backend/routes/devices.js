const express = require('express');
const router = express.Router();
const Device = require('../models/Device');
const Log = require('../models/Log');
const Command = require('../models/Command');
const os = require('os');

// Health check endpoint
router.get('/health', (req, res) => {
  res.json({ status: 'ok', time: new Date().toISOString() });
});

// POST /api/devices - Create a new device or return existing
router.post('/', async (req, res) => {
  try {
    const { name, ip, lab, status } = req.body;
    console.log('Device registration attempt:', req.body);
    if (!name || !ip || !lab) {
      return res.status(400).json({ error: 'name, ip, and lab are required' });
    }
    let device = await Device.findOne({ name, ip });
    if (device) {
      return res.status(200).json(device);
    }
    device = new Device({ name, ip, lab, status });
    await device.save();
    await Log.create({ deviceId: device._id, type: 'status', message: `Device registered with status ${status || 'Off'}` });
    res.status(201).json(device);
  } catch (error) {
    console.error('Device registration error:', error);
    res.status(500).json({ error: 'Failed to register device' });
  }
});

// GET /api/devices - List all devices with enhanced status tracking
router.get('/', async (req, res) => {
  try {
    const devices = await Device.find().sort({ lastSeen: -1 });
    const now = Date.now();
    const ONLINE_THRESHOLD = 30 * 1000; // 30 seconds
    
    const devicesWithEnhancedStatus = devices.map(d => {
      const deviceObj = d.toObject();
      const timeSinceLastSeen = now - new Date(d.lastSeen).getTime();
      const isOnline = timeSinceLastSeen < ONLINE_THRESHOLD;
      
      // Calculate uptime if device is online
      let uptime = deviceObj.uptime || 0;
      if (isOnline && d.firstSeen) {
        uptime = Math.floor((now - new Date(d.firstSeen).getTime()) / 1000);
      }
      
      return {
        ...deviceObj,
        isOnline,
        uptime,
        timeSinceLastSeen,
        statusText: isOnline ? 'Online' : timeSinceLastSeen < 60000 ? 'Recently Offline' : 'Offline'
      };
    });
    
    res.json(devicesWithEnhancedStatus);
  } catch (error) {
    console.error('Error fetching devices:', error);
    res.status(500).json({ error: 'Failed to fetch devices' });
  }
});

// GET /api/devices/:id/logs - Get device history
router.get('/:id/logs', async (req, res) => {
  const logs = await Log.find({ deviceId: req.params.id }).sort({ timestamp: -1 }).limit(50);
  res.json(logs);
});



// POST /api/devices/:id/status - Update device status with enhanced tracking
router.post('/:id/status', async (req, res) => {
  try {
    const { status, cpu, memory, processes, diskUsage, networkStats, uptime } = req.body;
    const now = new Date();
    const update = { 
      lastSeen: now,
      isOnline: true
    };
    
    if (status) update.status = status;
    if (cpu !== undefined) update.cpu = cpu;
    if (memory !== undefined) update.memory = memory;
    if (diskUsage !== undefined) update.diskUsage = diskUsage;
    if (networkStats !== undefined) update.networkStats = networkStats;
    if (uptime !== undefined) update.uptime = uptime;
    if (processes !== undefined) update.processes = processes;
    
    // Set firstSeen if not already set
    const device = await Device.findById(req.params.id);
    if (device && !device.firstSeen) {
      update.firstSeen = now;
    }
    
    const updatedDevice = await Device.findByIdAndUpdate(
      req.params.id,
      update,
      { new: true }
    );
    
    if (!updatedDevice) return res.status(404).json({ error: 'Device not found' });
    
    await Log.create({ 
      deviceId: updatedDevice._id, 
      type: 'status', 
      message: `Status update: CPU ${cpu || 'N/A'}%, Memory ${memory || 'N/A'}%, Processes ${processes ? processes.length : 0}`,
      details: { cpu, memory, diskUsage, uptime, processCount: processes ? processes.length : 0 }
    });
    
    res.json(updatedDevice);
  } catch (error) {
    console.error('Status update error:', error);
    res.status(500).json({ error: 'Failed to update device status' });
  }
});

// PUT /api/devices/:id - Update device status (for agent compatibility)
router.put('/:id', async (req, res) => {
  const { status, cpu, memory, processes, lastSeen, blocklist, procList } = req.body;
  const update = {};
  
  if (status !== undefined) update.status = status;
  if (cpu !== undefined) update.cpu = cpu;
  if (memory !== undefined) update.memory = memory;
  if (processes !== undefined) update.processes = processes;
  if (lastSeen !== undefined) update.lastSeen = new Date(lastSeen);
  if (blocklist !== undefined) update.blocklist = blocklist;
  if (procList !== undefined) update.procList = procList;
  
  // Always update lastSeen if not provided
  if (!lastSeen) update.lastSeen = new Date();
  
  const device = await Device.findByIdAndUpdate(
    req.params.id,
    update,
    { new: true }
  );
  
  if (!device) return res.status(404).json({ error: 'Device not found' });
  
  // Create appropriate log message
  let logMessage = `Status update: CPU ${cpu || 'N/A'}%, Memory ${memory || 'N/A'}%, Processes ${processes ? processes.length : 0}`;
  if (blocklist !== undefined) {
    logMessage += `, Blocklist updated: ${blocklist.length} domains`;
  }
  if (procList !== undefined) {
    logMessage += `, Process list updated: ${procList.length} processes`;
  }
  
  await Log.create({ 
    deviceId: device._id, 
    type: 'status', 
    message: logMessage
  });
  
  res.json(device);
});

// POST /api/devices/:id/command - Queue a command for the agent
router.post('/:id/command', async (req, res) => {
  const { command, params } = req.body;
  if (!command) return res.status(400).json({ error: 'Command required' });
  const cmd = await Command.create({ deviceId: req.params.id, command, params });
  await Log.create({ deviceId: req.params.id, type: 'command', message: `Command: ${command}${params ? ' ' + JSON.stringify(params) : ''}` });
  res.json({ success: true, command: cmd });
});

// GET /api/devices/:id/commands - Agent fetches pending commands
router.get('/:id/commands', async (req, res) => {
  const cmds = await Command.find({ deviceId: req.params.id, status: 'pending' });
  res.json({ commands: cmds });
});

// POST /api/devices/:id/commands/:cmdId/complete - Agent marks command as completed
router.post('/:id/commands/:cmdId/complete', async (req, res) => {
  const cmd = await Command.findOneAndUpdate(
    { _id: req.params.cmdId, deviceId: req.params.id },
    { status: 'completed', completedAt: new Date() },
    { new: true }
  );
  if (!cmd) return res.status(404).json({ error: 'Command not found' });
  await Log.create({ deviceId: req.params.id, type: 'command', message: `Command completed: ${cmd.command}` });
  res.json({ success: true });
});

// POST /api/devices/broadcast - Broadcast a command to all devices
router.post('/broadcast', async (req, res) => {
  try {
    const { command, params, message } = req.body;
    if (!command) return res.status(400).json({ error: 'Command required' });
    
    // Handle both params and message formats for backward compatibility
    const commandParams = params || (message ? { message } : {});
    
    const devices = await Device.find();
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ deviceId: device._id, command, params: commandParams });
      await Log.create({ deviceId: device._id, type: 'command', message: `Broadcast: ${command}${commandParams ? ' ' + JSON.stringify(commandParams) : ''}` });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results });
  } catch (error) {
    console.error('Broadcast command error:', error);
    res.status(500).json({ error: 'Failed to broadcast command' });
  }
});

// POST /api/devices/broadcast/block_websites - Broadcast block_websites command to all devices
router.post('/broadcast/block_websites', async (req, res) => {
  try {
    const { blocklist } = req.body;
    if (!Array.isArray(blocklist)) return res.status(400).json({ error: 'blocklist must be an array' });
    const devices = await Device.find();
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ deviceId: device._id, command: 'block_websites', params: { blocklist } });
      await Log.create({ deviceId: device._id, type: 'command', message: `Broadcast: block_websites ${JSON.stringify(blocklist)}` });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results });
  } catch (error) {
    console.error('Broadcast block_websites error:', error);
    res.status(500).json({ error: 'Failed to broadcast block_websites' });
  }
});

// POST /api/devices/broadcast/block_processes - Broadcast block_processes command to all devices
router.post('/broadcast/block_processes', async (req, res) => {
  try {
    const { procList } = req.body;
    if (!Array.isArray(procList)) return res.status(400).json({ error: 'procList must be an array' });
    const devices = await Device.find();
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ deviceId: device._id, command: 'block_processes', params: { proc_list: procList } });
      await Log.create({ deviceId: device._id, type: 'command', message: `Broadcast: block_processes ${JSON.stringify(procList)}` });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results });
  } catch (error) {
    console.error('Broadcast block_processes error:', error);
    res.status(500).json({ error: 'Failed to broadcast block_processes' });
  }
});

// POST /api/devices/broadcast/unblock_websites - Broadcast unblock_websites command to all devices
router.post('/broadcast/unblock_websites', async (req, res) => {
  try {
    const devices = await Device.find();
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ deviceId: device._id, command: 'unblock_websites', params: {} });
      await Log.create({ deviceId: device._id, type: 'command', message: 'Broadcast: unblock_websites' });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results });
  } catch (error) {
    console.error('Broadcast unblock_websites error:', error);
    res.status(500).json({ error: 'Failed to broadcast unblock_websites' });
  }
});

// POST /api/devices/broadcast/take_screenshots - Broadcast take_screenshot command to all devices
router.post('/broadcast/take_screenshots', async (req, res) => {
  try {
    const devices = await Device.find({ isOnline: true });
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ deviceId: device._id, command: 'take_screenshot', params: {} });
      await Log.create({ deviceId: device._id, type: 'command', message: 'Broadcast: take_screenshot' });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results, count: results.length });
  } catch (error) {
    console.error('Broadcast take_screenshots error:', error);
    res.status(500).json({ error: 'Failed to broadcast take_screenshots' });
  }
});

// POST /api/devices/broadcast/send_message - Broadcast send_message command to all devices
router.post('/broadcast/send_message', async (req, res) => {
  try {
    const { message, title = 'Lab Monitor Message' } = req.body;
    
    if (!message) {
      return res.status(400).json({ error: 'Message is required' });
    }

    const devices = await Device.find({ isOnline: true });
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ 
        deviceId: device._id, 
        command: 'send_message', 
        params: { message, title } 
      });
      await Log.create({ 
        deviceId: device._id, 
        type: 'command', 
        message: `Broadcast: send_message - "${message.substring(0, 50)}${message.length > 50 ? '...' : ''}"` 
      });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results, count: results.length });
  } catch (error) {
    console.error('Broadcast send_message error:', error);
    res.status(500).json({ error: 'Failed to broadcast send_message' });
  }
});

// POST /api/devices/broadcast/kill_process - Broadcast kill_process command to all devices
router.post('/broadcast/kill_process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) {
      return res.status(400).json({ error: 'process_name is required' });
    }
    
    const devices = await Device.find({ isOnline: true });
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ 
        deviceId: device._id, 
        command: 'kill_process', 
        params: { process_name } 
      });
      await Log.create({ 
        deviceId: device._id, 
        type: 'command', 
        message: `Broadcast: kill_process ${process_name}` 
      });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results, count: results.length });
  } catch (error) {
    console.error('Broadcast kill_process error:', error);
    res.status(500).json({ error: 'Failed to broadcast kill_process' });
  }
});

// POST /api/devices/broadcast/block_process - Broadcast block_process command to all devices
router.post('/broadcast/block_process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) {
      return res.status(400).json({ error: 'process_name is required' });
    }
    
    const devices = await Device.find({ isOnline: true });
    const results = [];
    for (const device of devices) {
      const cmd = await Command.create({ 
        deviceId: device._id, 
        command: 'block_process', 
        params: { process_name } 
      });
      await Log.create({ 
        deviceId: device._id, 
        type: 'command', 
        message: `Broadcast: block_process ${process_name}` 
      });
      results.push({ device: device._id, command: cmd });
    }
    res.json({ success: true, results, count: results.length });
  } catch (error) {
    console.error('Broadcast block_process error:', error);
    res.status(500).json({ error: 'Failed to broadcast block_process' });
  }
});

// POST /api/devices/:id/kill_process - Kill a process on the device
router.post('/:id/kill_process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) return res.status(400).json({ error: 'process_name required' });
    
    const cmd = await Command.create({ deviceId: req.params.id, command: 'kill_process', params: { process_name } });
    await Log.create({ deviceId: req.params.id, type: 'command', message: `Kill process: ${process_name}` });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Kill process command error:', error);
    res.status(500).json({ error: 'Failed to send kill process command' });
  }
});

// POST /api/devices/:id/block_process - Block a process on the device
router.post('/:id/block_process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) return res.status(400).json({ error: 'process_name required' });
    const cmd = await Command.create({ deviceId: req.params.id, command: 'block_process', params: { process_name } });
    await Log.create({ deviceId: req.params.id, type: 'command', message: `Block process: ${process_name}` });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Block process command error:', error);
    res.status(500).json({ error: 'Failed to send block process command' });
  }
});

// POST /api/devices/:id/lock - Lock the device screen
router.post('/:id/lock', async (req, res) => {
  try {
    const cmd = await Command.create({ deviceId: req.params.id, command: 'lock', params: {} });
    await Log.create({ deviceId: req.params.id, type: 'command', message: 'Lock screen command sent' });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Lock command error:', error);
    res.status(500).json({ error: 'Failed to send lock command' });
  }
});

// POST /api/devices/:id/shutdown - Shutdown the device
router.post('/:id/shutdown', async (req, res) => {
  try {
    const cmd = await Command.create({ deviceId: req.params.id, command: 'shutdown', params: {} });
    await Log.create({ deviceId: req.params.id, type: 'command', message: 'Shutdown command sent' });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Shutdown command error:', error);
    res.status(500).json({ error: 'Failed to send shutdown command' });
  }
});

// POST /api/devices/:id/show_message - Show a message on the device
router.post('/:id/show_message', async (req, res) => {
  try {
    const { message } = req.body;
    if (!message) return res.status(400).json({ error: 'message required' });
    
    const cmd = await Command.create({ deviceId: req.params.id, command: 'show_message', params: { message } });
    await Log.create({ deviceId: req.params.id, type: 'command', message: `Show message: ${message}` });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Show message command error:', error);
    res.status(500).json({ error: 'Failed to send show message command' });
  }
});

// POST /api/devices/:id/block_websites - Block websites on the device
router.post('/:id/block_websites', async (req, res) => {
  try {
    const { blocklist } = req.body;
    if (!Array.isArray(blocklist)) return res.status(400).json({ error: 'blocklist must be an array' });
    
    const cmd = await Command.create({ deviceId: req.params.id, command: 'block_websites', params: { blocklist } });
    await Log.create({ deviceId: req.params.id, type: 'command', message: `Block websites: ${JSON.stringify(blocklist)}` });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Block websites command error:', error);
    res.status(500).json({ error: 'Failed to send block websites command' });
  }
});

// POST /api/devices/:id/block_processes - Block processes on the device
router.post('/:id/block_processes', async (req, res) => {
  try {
    const { proc_list } = req.body;
    if (!Array.isArray(proc_list)) return res.status(400).json({ error: 'proc_list must be an array' });
    
    const cmd = await Command.create({ deviceId: req.params.id, command: 'block_processes', params: { proc_list } });
    await Log.create({ deviceId: req.params.id, type: 'command', message: `Block processes: ${JSON.stringify(proc_list)}` });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Block processes command error:', error);
    res.status(500).json({ error: 'Failed to send block processes command' });
  }
});

// POST /api/devices/:id/unblock_websites - Unblock all websites on the device
router.post('/:id/unblock_websites', async (req, res) => {
  try {
    const cmd = await Command.create({ deviceId: req.params.id, command: 'unblock_websites', params: {} });
    await Log.create({ deviceId: req.params.id, type: 'command', message: 'Unblock all websites' });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Unblock websites command error:', error);
    res.status(500).json({ error: 'Failed to send unblock websites command' });
  }
});

// POST /api/devices/:id/take_screenshot - Take screenshot on the device
router.post('/:id/take_screenshot', async (req, res) => {
  try {
    const cmd = await Command.create({ deviceId: req.params.id, command: 'take_screenshot', params: {} });
    await Log.create({ deviceId: req.params.id, type: 'command', message: 'Take screenshot' });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Take screenshot command error:', error);
    res.status(500).json({ error: 'Failed to send take screenshot command' });
  }
});

// POST /api/devices/:id/send_message - Send message to the device
router.post('/:id/send_message', async (req, res) => {
  try {
    const { message, title = 'Lab Monitor Message' } = req.body;
    
    if (!message) {
      return res.status(400).json({ error: 'Message is required' });
    }

    const cmd = await Command.create({ 
      deviceId: req.params.id, 
      command: 'send_message', 
      params: { message, title } 
    });
    await Log.create({ 
      deviceId: req.params.id, 
      type: 'command', 
      message: `Send message: "${message.substring(0, 50)}${message.length > 50 ? '...' : ''}"` 
    });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Send message command error:', error);
    res.status(500).json({ error: 'Failed to send message command' });
  }
});

// POST /api/devices/:id/take_screenshot - Take screenshot on the device
router.post('/:id/take_screenshot', async (req, res) => {
  try {
    const cmd = await Command.create({ deviceId: req.params.id, command: 'take_screenshot', params: {} });
    await Log.create({ deviceId: req.params.id, type: 'command', message: 'Take screenshot' });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Take screenshot command error:', error);
    res.status(500).json({ error: 'Failed to send take screenshot command' });
  }
});

// POST /api/devices/:id/send_message - Send message to the device
router.post('/:id/send_message', async (req, res) => {
  try {
    const { message, title = 'Lab Monitor Message' } = req.body;
    
    if (!message) {
      return res.status(400).json({ error: 'Message is required' });
    }

    const cmd = await Command.create({ 
      deviceId: req.params.id, 
      command: 'send_message', 
      params: { message, title } 
    });
    await Log.create({ 
      deviceId: req.params.id, 
      type: 'command', 
      message: `Send message: "${message.substring(0, 50)}${message.length > 50 ? '...' : ''}"` 
    });
    res.json({ success: true, command: cmd });
  } catch (error) {
    console.error('Send message command error:', error);
    res.status(500).json({ error: 'Failed to send message command' });
  }
});

// Screen Sharing endpoints
router.post('/screen-sharing/start', async (req, res) => {
  try {
    const { sourceDeviceId, targetDeviceIds, shareType } = req.body;
    
    if (!sourceDeviceId || !targetDeviceIds || !Array.isArray(targetDeviceIds)) {
      return res.status(400).json({ error: 'Invalid parameters' });
    }

    // Send screen sharing start command to source device
    await fetch(`http://localhost:4000/api/devices/${sourceDeviceId}/command`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        command: 'start_screen_sharing',
        params: { targetDevices: targetDeviceIds, shareType }
      })
    });

    // Send viewer mode command to target devices
    for (const targetId of targetDeviceIds) {
      await fetch(`http://localhost:4000/api/devices/${targetId}/command`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          command: 'start_viewer_mode',
          params: { sourceDevice: sourceDeviceId, shareType }
        })
      });
    }

    await Log.create({
      type: 'screen_sharing',
      message: `Screen sharing started: ${shareType} mode from ${sourceDeviceId} to ${targetDeviceIds.length} devices`,
      timestamp: new Date()
    });

    res.json({ success: true, message: 'Screen sharing started' });
  } catch (error) {
    console.error('Screen sharing start error:', error);
    res.status(500).json({ error: 'Failed to start screen sharing' });
  }
});

router.post('/screen-sharing/stop', async (req, res) => {
  try {
    // Get all devices and send stop commands
    const devices = await Device.find({});
    
    for (const device of devices) {
      try {
        await fetch(`http://localhost:4000/api/devices/${device._id}/command`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            command: 'stop_screen_sharing',
            params: {}
          })
        });
      } catch (error) {
        console.error(`Error stopping screen sharing on ${device.name}:`, error);
      }
    }

    await Log.create({
      type: 'screen_sharing',
      message: 'Screen sharing stopped for all devices',
      timestamp: new Date()
    });

    res.json({ success: true, message: 'Screen sharing stopped' });
  } catch (error) {
    console.error('Screen sharing stop error:', error);
    res.status(500).json({ error: 'Failed to stop screen sharing' });
  }
});

// Exam Mode endpoints
router.post('/exam-mode/start', async (req, res) => {
  try {
    const { examName, deviceIds, settings } = req.body;
    
    if (!examName || !deviceIds || !Array.isArray(deviceIds) || !settings) {
      return res.status(400).json({ error: 'Invalid parameters' });
    }

    // Create exam session record
    const examSession = {
      examName,
      deviceIds,
      settings,
      startTime: new Date(),
      status: 'active',
      totalDevices: deviceIds.length
    };

    // Send exam mode start commands to all target devices
    const results = [];
    for (const deviceId of deviceIds) {
      try {
        const device = await Device.findById(deviceId);
        if (!device) continue;

        // Create exam mode command with all settings
        const examCommand = {
          command: 'start_exam_mode',
          params: {
            examName,
            settings: {
              blockInternet: settings.blockInternet || false,
              blockUSB: settings.blockUSB || false,
              blockPrinting: settings.blockPrinting || false,
              lockScreens: settings.lockScreens || false,
              blockApplications: settings.blockApplications || [],
              allowApplications: settings.allowApplications || [],
              examDuration: settings.examDuration || 0, // in minutes
              preventLogout: settings.preventLogout || false,
              disableTaskManager: settings.disableTaskManager || false,
              disableAltTab: settings.disableAltTab || false,
              monitorScreens: settings.monitorScreens || false
            }
          }
        };

        const cmd = await Command.create({ 
          deviceId, 
          command: examCommand.command, 
          params: examCommand.params 
        });

        await Log.create({ 
          deviceId, 
          type: 'exam_mode', 
          message: `Exam mode started: ${examName} with settings: ${JSON.stringify(settings)}` 
        });

        results.push({ deviceId, success: true, command: cmd });
      } catch (error) {
        console.error(`Error starting exam mode on device ${deviceId}:`, error);
        results.push({ deviceId, success: false, error: error.message });
      }
    }

    // Store exam session in database (you might want to create an ExamSession model)
    // For now, we'll log it
    await Log.create({
      type: 'exam_session',
      message: `Exam session started: ${examName} on ${deviceIds.length} devices`,
      timestamp: new Date()
    });

    res.json({ 
      success: true, 
      examSession,
      results,
      message: `Exam mode started on ${results.filter(r => r.success).length} devices` 
    });
  } catch (error) {
    console.error('Exam mode start error:', error);
    res.status(500).json({ error: 'Failed to start exam mode' });
  }
});

router.post('/exam-mode/stop', async (req, res) => {
  try {
    const { examName, deviceIds } = req.body;
    
    const targetDevices = deviceIds || await Device.find().select('_id');
    const results = [];

    for (const device of targetDevices) {
      try {
        const deviceId = device._id || device;
        
        // Send exam mode stop command
        const cmd = await Command.create({ 
          deviceId, 
          command: 'stop_exam_mode', 
          params: { examName } 
        });

        await Log.create({ 
          deviceId, 
          type: 'exam_mode', 
          message: `Exam mode stopped: ${examName}` 
        });

        results.push({ deviceId, success: true, command: cmd });
      } catch (error) {
        console.error(`Error stopping exam mode on device ${device._id}:`, error);
        results.push({ deviceId: device._id, success: false, error: error.message });
      }
    }

    await Log.create({
      type: 'exam_session',
      message: `Exam session ended: ${examName}`,
      timestamp: new Date()
    });

    res.json({ 
      success: true, 
      results,
      message: `Exam mode stopped on ${results.filter(r => r.success).length} devices` 
    });
  } catch (error) {
    console.error('Exam mode stop error:', error);
    res.status(500).json({ error: 'Failed to stop exam mode' });
  }
});

// Get exam mode status for all devices
router.get('/exam-mode/status', async (req, res) => {
  try {
    const devices = await Device.find();
    const examStatus = devices.map(device => ({
      deviceId: device._id,
      deviceName: device.name,
      isOnline: (Date.now() - new Date(device.lastSeen).getTime()) < 30000,
      examMode: device.examMode || false,
      examName: device.examName || null,
      examStartTime: device.examStartTime || null
    }));

    res.json({ 
      success: true, 
      examStatus,
      totalDevices: devices.length,
      onlineDevices: examStatus.filter(d => d.isOnline).length,
      devicesInExamMode: examStatus.filter(d => d.examMode).length
    });
  } catch (error) {
    console.error('Exam mode status error:', error);
    res.status(500).json({ error: 'Failed to get exam mode status' });
  }
});

// Emergency override - immediately stop exam mode on specific device
router.post('/exam-mode/emergency-override/:deviceId', async (req, res) => {
  try {
    const { deviceId } = req.params;
    const { reason } = req.body;

    const device = await Device.findById(deviceId);
    if (!device) {
      return res.status(404).json({ error: 'Device not found' });
    }

    // Send emergency override command
    const cmd = await Command.create({ 
      deviceId, 
      command: 'emergency_override', 
      params: { reason: reason || 'Emergency override' } 
    });

    await Log.create({ 
      deviceId, 
      type: 'emergency_override', 
      message: `Emergency override: ${reason || 'No reason provided'}` 
    });

    res.json({ 
      success: true, 
      command: cmd,
      message: `Emergency override executed on ${device.name}` 
    });
  } catch (error) {
    console.error('Emergency override error:', error);
    res.status(500).json({ error: 'Failed to execute emergency override' });
  }
});

// Extend exam time for specific devices
router.post('/exam-mode/extend-time', async (req, res) => {
  try {
    const { deviceIds, additionalMinutes } = req.body;
    
    if (!deviceIds || !Array.isArray(deviceIds) || !additionalMinutes) {
      return res.status(400).json({ error: 'Invalid parameters' });
    }

    const results = [];
    for (const deviceId of deviceIds) {
      try {
        const cmd = await Command.create({ 
          deviceId, 
          command: 'extend_exam_time', 
          params: { additionalMinutes } 
        });

        await Log.create({ 
          deviceId, 
          type: 'exam_mode', 
          message: `Exam time extended by ${additionalMinutes} minutes` 
        });

        results.push({ deviceId, success: true, command: cmd });
      } catch (error) {
        console.error(`Error extending exam time on device ${deviceId}:`, error);
        results.push({ deviceId, success: false, error: error.message });
      }
    }

    res.json({ 
      success: true, 
      results,
      message: `Exam time extended on ${results.filter(r => r.success).length} devices` 
    });
  } catch (error) {
    console.error('Extend exam time error:', error);
    res.status(500).json({ error: 'Failed to extend exam time' });
  }
});

// Get exam mode statistics
router.get('/exam-mode/stats', async (req, res) => {
  try {
    const devices = await Device.find();
    const now = Date.now();
    const ONLINE_THRESHOLD = 30 * 1000;

    const stats = {
      totalDevices: devices.length,
      onlineDevices: devices.filter(d => (now - new Date(d.lastSeen).getTime()) < ONLINE_THRESHOLD).length,
      devicesInExamMode: devices.filter(d => d.examMode).length,
      examSessions: devices.filter(d => d.examName).map(d => ({
        deviceName: d.name,
        examName: d.examName,
        startTime: d.examStartTime,
        duration: d.examStartTime ? Math.floor((now - new Date(d.examStartTime).getTime()) / 60000) : 0
      })),
      recentExamLogs: await Log.find({ type: 'exam_mode' }).sort({ timestamp: -1 }).limit(10)
    };

    res.json({ success: true, stats });
  } catch (error) {
    console.error('Exam mode stats error:', error);
    res.status(500).json({ error: 'Failed to get exam mode statistics' });
  }
});

// GET /api/groups - List all unique groups
router.get('/groups', async (req, res) => {
  const groups = await Device.distinct('group');
  res.json(groups.filter(g => g));
});

// POST /api/groups - Create a new group (just a name, no DB collection needed)
router.post('/groups', async (req, res) => {
  const { group } = req.body;
  if (!group) return res.status(400).json({ error: 'Group name required' });
  // No-op: groups are just strings, but respond as if created
  res.status(201).json({ group });
});

// PUT /api/devices/:id/group - Assign device to a group
router.put('/:id/group', async (req, res) => {
  const { group } = req.body;
  const device = await Device.findByIdAndUpdate(req.params.id, { group }, { new: true });
  if (!device) return res.status(404).json({ error: 'Device not found' });
  await Log.create({ deviceId: device._id, type: 'status', message: `Assigned to group: ${group}` });
  res.json(device);
});

// GET /api/devices/export - Export all devices as CSV
router.get('/export', async (req, res) => {
  const devices = await Device.find();
  const header = ['Name', 'IP', 'Lab', 'Group', 'Status', 'LastSeen', 'CPU', 'Memory'];
  const rows = devices.map(d => [d.name, d.ip, d.lab, d.group || '', d.status, d.lastSeen ? d.lastSeen.toISOString() : '', d.cpu || '', d.memory || '']);
  const csv = [header, ...rows].map(r => r.map(x => `"${x}"`).join(',')).join('\n');
  res.setHeader('Content-Type', 'text/csv');
  res.setHeader('Content-Disposition', 'attachment; filename="devices.csv"');
  res.send(csv);
});

// GET /api/logs/export - Export all logs as CSV (optionally filter by device)
router.get('/logs/export', async (req, res) => {
  const { deviceId } = req.query;
  const logs = await Log.find(deviceId ? { deviceId } : {}).populate('deviceId');
  const header = ['Device', 'Type', 'Message', 'Timestamp'];
  const rows = logs.map(l => [l.deviceId?.name || '', l.type, l.message, l.timestamp ? l.timestamp.toISOString() : '']);
  const csv = [header, ...rows].map(r => r.map(x => `"${x}"`).join(',')).join('\n');
  res.setHeader('Content-Type', 'text/csv');
  res.setHeader('Content-Disposition', 'attachment; filename="logs.csv"');
  res.send(csv);
});

// GET /api/logs - Get all logs (optionally filter by deviceId, type, search)
router.get('/logs', async (req, res) => {
  const { deviceId, type, search } = req.query;
  let query = {};
  if (deviceId) query.deviceId = deviceId;
  if (type) query.type = type;
  if (search) query.message = { $regex: search, $options: 'i' };
  const logs = await Log.find(query).populate('deviceId').sort({ timestamp: -1 }).limit(200);
  res.json(logs);
});

// GET /api/logs/export - Export logs as CSV
router.get('/logs/export', async (req, res) => {
  const { deviceId, type, search } = req.query;
  let query = {};
  if (deviceId) query.deviceId = deviceId;
  if (type) query.type = type;
  if (search) query.message = { $regex: search, $options: 'i' };
  
  try {
    const logs = await Log.find(query).populate('deviceId').sort({ timestamp: -1 });
    
    // Create CSV content
    const csvHeader = 'Timestamp,Device,Type,Message\n';
    const csvRows = logs.map(log => {
      const deviceName = log.deviceId ? log.deviceId.name : 'Unknown';
      const timestamp = new Date(log.timestamp).toISOString();
      const message = log.message.replace(/"/g, '""'); // Escape quotes
      return `"${timestamp}","${deviceName}","${log.type}","${message}"`;
    }).join('\n');
    
    const csvContent = csvHeader + csvRows;
    
    res.setHeader('Content-Type', 'text/csv');
    res.setHeader('Content-Disposition', 'attachment; filename="labmonitor_logs.csv"');
    res.send(csvContent);
  } catch (error) {
    console.error('Export error:', error);
    res.status(500).json({ error: 'Failed to export logs' });
  }
});

// Network Monitoring endpoint
router.get('/:id/network-stats', async (req, res) => {
  const { id } = req.params;
  const { range = '1h' } = req.query;
  
  try {
    const device = await Device.findById(id);
    if (!device) {
      return res.status(404).json({ error: 'Device not found' });
    }

    // Calculate time range
    const now = new Date();
    let startTime;
    switch (range) {
      case '1h':
        startTime = new Date(now.getTime() - 60 * 60 * 1000);
        break;
      case '6h':
        startTime = new Date(now.getTime() - 6 * 60 * 60 * 1000);
        break;
      case '24h':
        startTime = new Date(now.getTime() - 24 * 60 * 60 * 1000);
        break;
      default:
        startTime = new Date(now.getTime() - 60 * 60 * 1000);
    }

    // Get network logs for the device
    const networkLogs = await Log.find({
      deviceId: id,
      type: 'network',
      timestamp: { $gte: startTime }
    }).sort({ timestamp: -1 });

    // Calculate network statistics
    const stats = {
      downloadSpeed: 0,
      uploadSpeed: 0,
      dataUsed: 0,
      latency: 0,
      connections: [],
      alerts: []
    };

    if (networkLogs.length > 0) {
      // Calculate average speeds and data usage
      let totalDownload = 0;
      let totalUpload = 0;
      let totalData = 0;
      let totalLatency = 0;
      let latencyCount = 0;

      networkLogs.forEach(log => {
        const data = log.data || {};
        if (data.downloadSpeed) totalDownload += data.downloadSpeed;
        if (data.uploadSpeed) totalUpload += data.uploadSpeed;
        if (data.dataUsed) totalData += data.dataUsed;
        if (data.latency) {
          totalLatency += data.latency;
          latencyCount++;
        }
        if (data.connections) {
          stats.connections = data.connections;
        }
      });

      const count = networkLogs.length;
      stats.downloadSpeed = Math.round((totalDownload / count) * 100) / 100;
      stats.uploadSpeed = Math.round((totalUpload / count) * 100) / 100;
      stats.dataUsed = Math.round((totalData / 1024) * 100) / 100; // Convert to GB
      stats.latency = latencyCount > 0 ? Math.round(totalLatency / latencyCount) : 0;
    }

    // Get network alerts
    const networkAlerts = await Log.find({
      deviceId: id,
      type: 'network_alert',
      timestamp: { $gte: startTime }
    }).sort({ timestamp: -1 }).limit(10);

    stats.alerts = networkAlerts.map(alert => ({
      message: alert.message,
      timestamp: alert.timestamp
    }));

    res.json(stats);
  } catch (error) {
    console.error('Network stats error:', error);
    res.status(500).json({ error: 'Failed to get network statistics' });
  }
});

// GET /api/devices/stats - Get system statistics
router.get('/stats', async (req, res) => {
  try {
    const devices = await Device.find();
    const logs = await Log.find().sort({ timestamp: -1 }).limit(100);
    
    const stats = {
      totalDevices: devices.length,
      onlineDevices: devices.filter(d => d.isOnline).length,
      offlineDevices: devices.filter(d => !d.isOnline).length,
      totalProcesses: devices.reduce((sum, d) => sum + (d.processes?.length || 0), 0),
      blockedProcesses: devices.reduce((sum, d) => sum + (d.procList?.length || 0), 0),
      recentLogs: logs.length,
      averageCPU: devices.length > 0 ? devices.reduce((sum, d) => sum + (d.cpu || 0), 0) / devices.length : 0,
      averageMemory: devices.length > 0 ? devices.reduce((sum, d) => sum + (d.memory || 0), 0) / devices.length : 0
    };
    
    res.json(stats);
  } catch (error) {
    console.error('Stats error:', error);
    res.status(500).json({ error: 'Failed to get system statistics' });
  }
});

// POST /api/devices/bulk/kill-process - Kill process on all devices
router.post('/bulk/kill-process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) return res.status(400).json({ error: 'process_name required' });
    
    const devices = await Device.find({ isOnline: true });
    const commands = devices.map(device => 
      Command.create({ 
        deviceId: device._id, 
        command: 'kill_process', 
        params: { process_name } 
      })
    );
    
    await Promise.all(commands);
    await Log.create({ 
      type: 'bulk_command', 
      message: `Bulk kill process: ${process_name} on ${devices.length} devices` 
    });
    
    res.json({ success: true, devicesAffected: devices.length });
  } catch (error) {
    console.error('Bulk kill error:', error);
    res.status(500).json({ error: 'Failed to kill process on devices' });
  }
});

// POST /api/devices/bulk/block-process - Block process on all devices
router.post('/bulk/block-process', async (req, res) => {
  try {
    const { process_name } = req.body;
    if (!process_name) return res.status(400).json({ error: 'process_name required' });
    
    const devices = await Device.find({ isOnline: true });
    const commands = devices.map(device => 
      Command.create({ 
        deviceId: device._id, 
        command: 'block_process', 
        params: { process_name } 
      })
    );
    
    await Promise.all(commands);
    await Log.create({ 
      type: 'bulk_command', 
      message: `Bulk block process: ${process_name} on ${devices.length} devices` 
    });
    
    res.json({ success: true, devicesAffected: devices.length });
  } catch (error) {
    console.error('Bulk block error:', error);
    res.status(500).json({ error: 'Failed to block process on devices' });
  }
});

// GET /api/devices/report - Generate comprehensive report
router.get('/report', async (req, res) => {
  try {
    const devices = await Device.find();
    const logs = await Log.find().sort({ timestamp: -1 }).limit(1000);
    const commands = await Command.find().sort({ createdAt: -1 }).limit(100);
    
    const report = {
      timestamp: new Date().toISOString(),
      summary: {
        totalDevices: devices.length,
        onlineDevices: devices.filter(d => d.isOnline).length,
        offlineDevices: devices.filter(d => !d.isOnline).length,
        totalProcesses: devices.reduce((sum, d) => sum + (d.processes?.length || 0), 0),
        blockedProcesses: devices.reduce((sum, d) => sum + (d.procList?.length || 0), 0),
        totalLogs: logs.length,
        totalCommands: commands.length,
        averageCPU: devices.length > 0 ? Math.round(devices.reduce((sum, d) => sum + (d.cpu || 0), 0) / devices.length) : 0,
        averageMemory: devices.length > 0 ? Math.round(devices.reduce((sum, d) => sum + (d.memory || 0), 0) / devices.length) : 0
      },
      devices: devices.map(d => ({
        id: d._id,
        name: d.name,
        ip: d.ip,
        lab: d.lab,
        status: d.status,
        isOnline: d.isOnline,
        cpu: d.cpu,
        memory: d.memory,
        diskUsage: d.diskUsage,
        uptime: d.uptime,
        processes: d.processes?.length || 0,
        blockedProcesses: d.procList?.length || 0,
        blockedWebsites: d.blocklist?.length || 0,
        lastSeen: d.lastSeen,
        examMode: d.examMode
      })),
      recentLogs: logs.slice(0, 100),
      recentCommands: commands.slice(0, 50),
      labs: devices.reduce((acc, device) => {
        const lab = device.lab || 'Unknown';
        acc[lab] = (acc[lab] || 0) + 1;
        return acc;
      }, {})
    };
    
    res.json(report);
  } catch (error) {
    console.error('Report error:', error);
    res.status(500).json({ error: 'Failed to generate report' });
  }
});

router.get('/admin-ip', (req, res) => {
  const interfaces = os.networkInterfaces();
  let ip = 'localhost';
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        ip = iface.address;
        break;
      }
    }
  }
  res.json({ adminIp: ip });
});

// GET /api/devices/statistics - Get device statistics
router.get('/statistics', async (req, res) => {
  try {
    const devices = await Device.find();
    const now = Date.now();
    const ONLINE_THRESHOLD = 30 * 1000; // 30 seconds
    
    const stats = {
      total: devices.length,
      online: 0,
      offline: 0,
      recentlyOffline: 0,
      labs: {},
      averageCPU: 0,
      averageMemory: 0,
      averageDiskUsage: 0,
      totalProcesses: 0,
      examModeActive: 0
    };
    
    let totalCPU = 0;
    let totalMemory = 0;
    let totalDiskUsage = 0;
    let onlineCount = 0;
    
    devices.forEach(device => {
      const timeSinceLastSeen = now - new Date(device.lastSeen).getTime();
      const isOnline = timeSinceLastSeen < ONLINE_THRESHOLD;
      
      if (isOnline) {
        stats.online++;
        onlineCount++;
        if (device.cpu !== undefined) totalCPU += device.cpu;
        if (device.memory !== undefined) totalMemory += device.memory;
        if (device.diskUsage !== undefined) totalDiskUsage += device.diskUsage;
        if (device.processes) stats.totalProcesses += device.processes.length;
      } else {
        stats.offline++;
        if (timeSinceLastSeen < 60000) { // Less than 1 minute
          stats.recentlyOffline++;
        }
      }
      
      // Count by lab
      const lab = device.lab || 'Unknown';
      stats.labs[lab] = (stats.labs[lab] || 0) + 1;
      
      // Count exam mode devices
      if (device.examMode) {
        stats.examModeActive++;
      }
    });
    
    // Calculate averages
    if (onlineCount > 0) {
      stats.averageCPU = Math.round(totalCPU / onlineCount);
      stats.averageMemory = Math.round(totalMemory / onlineCount);
      stats.averageDiskUsage = Math.round(totalDiskUsage / onlineCount);
    }
    
    res.json(stats);
  } catch (error) {
    console.error('Error getting device statistics:', error);
    res.status(500).json({ error: 'Failed to get device statistics' });
  }
});

// Smart refresh endpoint - returns only changed data
router.get('/smart-refresh', async (req, res) => {
  try {
    const lastUpdate = req.query.lastUpdate ? new Date(req.query.lastUpdate) : new Date(0);
    
    // Get all devices with their last update times
    const devices = await Device.find({}).sort({ lastSeen: -1 });
    
    // Filter devices that have been updated since lastUpdate
    const changedDevices = devices.filter(device => {
      const deviceLastUpdate = new Date(device.lastSeen || device.updatedAt);
      return deviceLastUpdate > lastUpdate;
    });
    
    // Calculate system stats
    const total = devices.length;
    const online = devices.filter(d => d.isOnline).length;
    const offline = total - online;
    
    const onlineDevices = devices.filter(d => d.isOnline);
    const avgCPU = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.cpu || 0), 0) / onlineDevices.length : 0;
    const avgMemory = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.memory || 0), 0) / onlineDevices.length : 0;
    const avgDiskUsage = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.diskUsage || 0), 0) / onlineDevices.length : 0;
    
    const systemStats = {
      totalDevices: total,
      onlineDevices: online,
      offlineDevices: offline,
      averageCPU: Math.round(avgCPU),
      averageMemory: Math.round(avgMemory),
      averageDiskUsage: Math.round(avgDiskUsage)
    };
    
    // Get recent logs for notifications
    const recentLogs = await Log.find({
      timestamp: { $gte: lastUpdate }
    }).sort({ timestamp: -1 }).limit(10);
    
    res.json({
      success: true,
      hasChanges: changedDevices.length > 0 || recentLogs.length > 0,
      changedDevices: changedDevices.map(device => ({
        _id: device._id,
        name: device.name,
        ip: device.ip,
        isOnline: device.isOnline,
        cpu: device.cpu,
        memory: device.memory,
        diskUsage: device.diskUsage,
        processes: device.processes,
        lab: device.lab,
        lastSeen: device.lastSeen,
        updatedAt: device.updatedAt
      })),
      systemStats,
      recentLogs: recentLogs.map(log => ({
        _id: log._id,
        deviceId: log.deviceId,
        type: log.type,
        message: log.message,
        timestamp: log.timestamp
      })),
      serverTime: new Date().toISOString()
    });
    
  } catch (error) {
    console.error('Smart refresh error:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Failed to refresh data',
      hasChanges: false 
    });
  }
});

module.exports = router; 