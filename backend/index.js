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

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'LabMonitor backend is running.' });
});

// Devices API
app.use('/api/devices', require('./routes/devices'));
app.use('/api', require('./routes/users'));

const PORT = process.env.PORT || 4000;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`LabMonitor backend running on port ${PORT}`);
}); 