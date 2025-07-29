const express = require('express');
const cors = require('cors');
require('dotenv').config();
const mongoose = require('mongoose');

const app = express();
app.use(cors());
app.use(express.json());

// Connect to MongoDB
mongoose.connect(process.env.MONGODB_URI || 'mongodb://localhost:27017/labmonitor', {
  useNewUrlParser: true,
  useUnifiedTopology: true,
});

// Root endpoint for health checks
app.get('/', (req, res) => {
  res.json({ 
    status: 'ok', 
    message: 'LabMonitor backend is running.',
    version: '1.0.0',
    timestamp: new Date().toISOString()
  });
});

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'LabMonitor backend is running.' });
});

// API Routes
app.use('/api/devices', require('./routes/devices'));
app.use('/api/exam', require('./routes/exam'));
app.use('/api/logs', require('./routes/logs'));
app.use('/api/settings', require('./routes/settings'));
app.use('/api', require('./routes/users'));

const PORT = 4000;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`LabMonitor backend running on port ${PORT}`);
}); 