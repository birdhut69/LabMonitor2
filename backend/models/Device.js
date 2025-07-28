const mongoose = require('mongoose');

const deviceSchema = new mongoose.Schema({
  name: { type: String, required: true },
  ip: { type: String, required: true },
  lab: { type: String, required: true },
  status: { type: String, default: 'Off' },
  isOnline: { type: Boolean, default: false },
  lastSeen: { type: Date, default: Date.now },
  firstSeen: { type: Date, default: Date.now },
  uptime: { type: Number, default: 0 }, // in seconds
  cpu: { type: Number },
  memory: { type: Number },
  diskUsage: { type: Number }, // percentage
  networkStats: {
    bytesSent: { type: Number, default: 0 },
    bytesReceived: { type: Number, default: 0 },
    packetsSent: { type: Number, default: 0 },
    packetsReceived: { type: Number, default: 0 }
  },
  // Update processes to be an array of objects
  processes: [{
    name: String,
    pid: Number,
    cpu: Number,
    memory: Number,
    status: String
  }],
  group: { type: String, default: '' },
  
  // Exam Mode fields
  examMode: { type: Boolean, default: false },
  examName: { type: String, default: null },
  examStartTime: { type: Date, default: null },
  examSettings: {
    blockInternet: { type: Boolean, default: false },
    blockUSB: { type: Boolean, default: false },
    blockPrinting: { type: Boolean, default: false },
    lockScreens: { type: Boolean, default: false },
    blockApplications: [{ type: String }],
    allowApplications: [{ type: String }],
    examDuration: { type: Number, default: 0 }, // in minutes
    preventLogout: { type: Boolean, default: false },
    disableTaskManager: { type: Boolean, default: false },
    disableAltTab: { type: Boolean, default: false },
    monitorScreens: { type: Boolean, default: false }
  },
  
  // Blocklist fields (existing)
  blocklist: [{ type: String }],
  procList: [{ type: String }]
});

module.exports = mongoose.model('Device', deviceSchema); 