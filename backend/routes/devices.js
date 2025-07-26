const express = require('express');
const router = express.Router();
const Device = require('../models/Device');
const Log = require('../models/Log');
const Command = require('../models/Command');

// POST /api/devices - Create a new device or return existing
router.post('/', async (req, res) => {
  const { name, ip, lab, status } = req.body;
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
});

// GET /api/devices - List all devices with isOnline field
router.get('/', async (req, res) => {
  const devices = await Device.find();
  const now = Date.now();
  const ONLINE_THRESHOLD = 30 * 1000; // 30 seconds
  const devicesWithOnline = devices.map(d => ({
    ...d.toObject(),
    isOnline: (now - new Date(d.lastSeen).getTime()) < ONLINE_THRESHOLD
  }));
  res.json(devicesWithOnline);
});

// GET /api/devices/:id/logs - Get device history
router.get('/:id/logs', async (req, res) => {
  const logs = await Log.find({ deviceId: req.params.id }).sort({ timestamp: -1 }).limit(50);
  res.json(logs);
});

// POST /api/devices/:id/status - Update device status (on/off) and metrics
router.post('/:id/status', async (req, res) => {
  const { status, cpu, memory, processes } = req.body;
  const update = { lastSeen: new Date() };
  if (status) update.status = status;
  if (cpu !== undefined) update.cpu = cpu;
  if (memory !== undefined) update.memory = memory;
  if (processes !== undefined) update.processes = processes;
  const device = await Device.findByIdAndUpdate(
    req.params.id,
    update,
    { new: true }
  );
  if (!device) return res.status(404).json({ error: 'Device not found' });
  await Log.create({ deviceId: device._id, type: 'status', message: `Status update: ${JSON.stringify(req.body)}` });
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
  res.json(cmds);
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
  const { command, params } = req.body;
  if (!command) return res.status(400).json({ error: 'Command required' });
  const devices = await Device.find();
  const results = [];
  for (const device of devices) {
    const cmd = await Command.create({ deviceId: device._id, command, params });
    await Log.create({ deviceId: device._id, type: 'command', message: `Broadcast: ${command}${params ? ' ' + JSON.stringify(params) : ''}` });
    results.push({ device: device._id, command: cmd });
  }
  res.json({ success: true, results });
});

// POST /api/devices/broadcast/block_websites - Broadcast block_websites command to all devices
router.post('/broadcast/block_websites', async (req, res) => {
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
});

// POST /api/devices/broadcast/block_processes - Broadcast block_processes command to all devices
router.post('/broadcast/block_processes', async (req, res) => {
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
});

// Screen Sharing endpoints
router.post('/screen-sharing/start', async (req, res) => {
  const { sourceDeviceId, targetDeviceIds, shareType } = req.body;
  
  if (!sourceDeviceId || !targetDeviceIds || !Array.isArray(targetDeviceIds)) {
    return res.status(400).json({ error: 'Invalid parameters' });
  }

  try {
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
  const { examName, deviceIds, settings } = req.body;
  
  if (!examName || !deviceIds || !Array.isArray(deviceIds) || !settings) {
    return res.status(400).json({ error: 'Invalid parameters' });
  }

  try {
    // Send exam mode start command to all target devices
    for (const deviceId of deviceIds) {
      try {
        await fetch(`http://localhost:4000/api/devices/${deviceId}/command`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            command: 'start_exam_mode',
            params: { examName, settings }
          })
        });
      } catch (error) {
        console.error(`Error starting exam mode on device ${deviceId}:`, error);
      }
    }

    await Log.create({
      type: 'exam_mode',
      message: `Exam mode started: ${examName} on ${deviceIds.length} devices`,
      timestamp: new Date()
    });

    res.json({ success: true, message: 'Exam mode started' });
  } catch (error) {
    console.error('Exam mode start error:', error);
    res.status(500).json({ error: 'Failed to start exam mode' });
  }
});

router.post('/exam-mode/stop', async (req, res) => {
  try {
    // Get all devices and send exam mode stop command
    const devices = await Device.find({});
    
    for (const device of devices) {
      try {
        await fetch(`http://localhost:4000/api/devices/${device._id}/command`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            command: 'stop_exam_mode',
            params: {}
          })
        });
      } catch (error) {
        console.error(`Error stopping exam mode on ${device.name}:`, error);
      }
    }

    await Log.create({
      type: 'exam_mode',
      message: 'Exam mode stopped for all devices',
      timestamp: new Date()
    });

    res.json({ success: true, message: 'Exam mode stopped' });
  } catch (error) {
    console.error('Exam mode stop error:', error);
    res.status(500).json({ error: 'Failed to stop exam mode' });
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

module.exports = router; 