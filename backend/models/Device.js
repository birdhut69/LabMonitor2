const mongoose = require('mongoose');

const deviceSchema = new mongoose.Schema({
  name: { type: String, required: true },
  ip: { type: String, required: true },
  lab: { type: String, required: true },
  group: { type: String, default: '' },
  status: { type: String, enum: ['On', 'Off'], default: 'Off' },
  lastSeen: { type: Date, default: Date.now },
  cpu: { type: Number },
  memory: { type: Number },
  processes: { type: [String] }
});

module.exports = mongoose.model('Device', deviceSchema); 