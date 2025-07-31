const express = require('express');
const cors = require('cors');
const http = require('http');
require('dotenv').config();
const mongoose = require('mongoose');

const app = express();
const server = http.createServer(app);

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
app.use('/api/screen-viewing', require('./routes/screen-viewing'));
app.use('/api', require('./routes/users'));

// Initialize WebSocket server for real-time screen viewing
const ScreenshotWebSocketServer = require('./websocket-server');
const screenshotWSS = new ScreenshotWebSocketServer(server);

// Make WebSocket server available to routes
app.locals.screenshotWSS = screenshotWSS;

const PORT = 4000;
server.listen(PORT, '0.0.0.0', () => {
  console.log(`LabMonitor backend running on port ${PORT}`);
}); 