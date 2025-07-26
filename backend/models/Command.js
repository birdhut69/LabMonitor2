const mongoose = require('mongoose');

const commandSchema = new mongoose.Schema({
  deviceId: { type: mongoose.Schema.Types.ObjectId, ref: 'Device', required: true },
  command: { type: String, required: true }, // e.g., 'lock', 'shutdown', 'show_message'
  params: { type: Object },
  status: { type: String, enum: ['pending', 'completed'], default: 'pending' },
  createdAt: { type: Date, default: Date.now },
  completedAt: { type: Date },
});

module.exports = mongoose.model('Command', commandSchema); 