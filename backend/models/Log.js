const mongoose = require('mongoose');

const logSchema = new mongoose.Schema({
  deviceId: { type: mongoose.Schema.Types.ObjectId, ref: 'Device', required: false },
  type: { type: String, required: true }, // e.g., 'status', 'command', 'alert', 'error', 'exam_mode', 'bulk_command'
  message: { type: String, required: true },
  details: { type: mongoose.Schema.Types.Mixed, default: {} },
  timestamp: { type: Date, default: Date.now },
});

module.exports = mongoose.model('Log', logSchema); 