const express = require('express');
const cors = require('cors');
const http = require('http');
const mongoose = require('mongoose');
const rateLimit = require('express-rate-limit');
const helmet = require('helmet');
const compression = require('compression');
const morgan = require('morgan');
const path = require('path');
require('dotenv').config();

// Import routes
const authRoutes = require('./routes/auth');
const devicesRoutes = require('./routes/devices');
const usersRoutes = require('./routes/users');
const logsRoutes = require('./routes/logs');
const settingsRoutes = require('./routes/settings');
const examRoutes = require('./routes/exam');
const screenViewingRoutes = require('./routes/screen-viewing');

// Import models
const Device = require('./models/Device');
const Log = require('./models/Log');
const Settings = require('./models/Settings');

// Import WebSocket servers
const ScreenshotWebSocketServer = require('./websocket-server');
const WebRTCSignalingServer = require('./webrtc-server');

// Create Express app
const app = express();
const server = http.createServer(app);

// Security middleware
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com"],
      fontSrc: ["'self'", "https://fonts.gstatic.com"],
      scriptSrc: ["'self'"],
      imgSrc: ["'self'", "data:", "blob:"],
      connectSrc: ["'self'", "ws:", "wss:"],
    },
  },
  crossOriginEmbedderPolicy: false,
}));

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 1000, // limit each IP to 1000 requests per windowMs
  message: {
    error: 'Too many requests from this IP, please try again later.',
  },
  standardHeaders: true,
  legacyHeaders: false,
});

app.use('/api/', limiter);

// Compression middleware
app.use(compression());

// Logging middleware
if (process.env.NODE_ENV === 'production') {
  app.use(morgan('combined'));
} else {
  app.use(morgan('dev'));
}

// CORS configuration
const corsOptions = {
  origin: process.env.NODE_ENV === 'production' 
    ? ['https://yourdomain.com'] 
    : ['http://localhost:3000', 'http://localhost:5173', 'http://127.0.0.1:5173'],
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-Requested-With'],
};

app.use(cors(corsOptions));

// Body parsing middleware
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

// Static files (for production)
if (process.env.NODE_ENV === 'production') {
  app.use(express.static(path.join(__dirname, '../frontend/dist')));
}

// Database connection with retry logic
const connectDB = async () => {
  const maxRetries = 5;
  let retries = 0;

  while (retries < maxRetries) {
    try {
      const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/labmonitor';
      await mongoose.connect(mongoURI, {
        useNewUrlParser: true,
        useUnifiedTopology: true,
        serverSelectionTimeoutMS: 5000,
        socketTimeoutMS: 45000,
      });
      
      console.log('✅ MongoDB connected successfully');
      
      // Create indexes for better performance
      await Device.createIndexes();
      await Log.createIndexes();
      await Settings.createIndexes();
      
      console.log('✅ Database indexes created');
      break;
    } catch (error) {
      retries++;
      console.error(`❌ MongoDB connection attempt ${retries} failed:`, error.message);
      
      if (retries === maxRetries) {
        console.error('❌ Failed to connect to MongoDB after maximum retries');
        process.exit(1);
      }
      
      // Wait before retrying
      await new Promise(resolve => setTimeout(resolve, 5000));
    }
  }
};

// Initialize database with default settings
const initializeDatabase = async () => {
  try {
    // Check if settings exist
    const settingsCount = await Settings.countDocuments();
    
    if (settingsCount === 0) {
      console.log('📝 Initializing database with default settings...');
      
      const defaultSettings = new Settings({
        system: {
          autoRefresh: true,
          refreshInterval: 5000,
          maxLogEntries: 1000,
          logRetentionDays: 30,
        },
        security: {
          sessionTimeout: 3600,
          maxLoginAttempts: 5,
          passwordPolicy: {
            minLength: 8,
            requireUppercase: true,
            requireLowercase: true,
            requireNumbers: true,
            requireSpecialChars: true,
          },
          ipWhitelist: [],
          twoFactorAuth: false,
        },
        notifications: {
          emailNotifications: false,
          emailServer: {
            host: '',
            port: 587,
            secure: false,
            username: '',
            password: '',
          },
          webhookUrl: '',
          alertThresholds: {
            cpuUsage: 80,
            memoryUsage: 80,
            diskUsage: 90,
          },
        },
        network: {
          allowedIPs: [],
          blockedIPs: [],
          firewallRules: [],
          vpnRequired: false,
        },
        agent: {
          updateInterval: 30,
          commandTimeout: 60,
          maxRetries: 3,
          autoRestart: true,
          logLevel: 'INFO',
        },
        ui: {
          theme: 'light',
          language: 'en',
          timezone: 'UTC',
          dateFormat: 'YYYY-MM-DD',
          timeFormat: 'HH:mm:ss',
        },
      });
      
      await defaultSettings.save();
      console.log('✅ Default settings created');
    }
  } catch (error) {
    console.error('❌ Error initializing database:', error);
  }
};

// Health check endpoint
app.get('/api/health', async (req, res) => {
  try {
    // Check database connection
    const dbStatus = mongoose.connection.readyState === 1 ? 'connected' : 'disconnected';
    
    // Check system resources
    const memUsage = process.memoryUsage();
    const uptime = process.uptime();
    
    res.json({
      status: 'healthy',
      timestamp: new Date().toISOString(),
      database: dbStatus,
      uptime: Math.floor(uptime),
      memory: {
        used: Math.round(memUsage.heapUsed / 1024 / 1024),
        total: Math.round(memUsage.heapTotal / 1024 / 1024),
        external: Math.round(memUsage.external / 1024 / 1024),
      },
      version: process.env.npm_package_version || '1.0.0',
      environment: process.env.NODE_ENV || 'development',
    });
  } catch (error) {
    res.status(500).json({
      status: 'unhealthy',
      error: error.message,
      timestamp: new Date().toISOString(),
    });
  }
});

// API routes
app.use('/api/auth', authRoutes);
app.use('/api/devices', devicesRoutes);
app.use('/api/users', usersRoutes);
app.use('/api/logs', logsRoutes);
app.use('/api/settings', settingsRoutes);
app.use('/api/exam', examRoutes);
app.use('/api/screen-viewing', screenViewingRoutes);

// Admin IP endpoint
app.get('/api/devices/admin-ip', (req, res) => {
  const adminIp = req.ip || req.connection.remoteAddress || req.socket.remoteAddress;
  res.json({ adminIp });
});

// Initialize WebSocket server for real-time screen viewing
const screenshotWSS = new ScreenshotWebSocketServer(server);
app.locals.screenshotWSS = screenshotWSS;

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('❌ Server error:', err);
  
  // Log error details
  const errorDetails = {
    message: err.message,
    stack: process.env.NODE_ENV === 'development' ? err.stack : undefined,
    timestamp: new Date().toISOString(),
    url: req.url,
    method: req.method,
    ip: req.ip,
    userAgent: req.get('User-Agent'),
  };
  
  console.error('Error details:', JSON.stringify(errorDetails, null, 2));
  
  // Send appropriate error response
  if (err.name === 'ValidationError') {
    return res.status(400).json({
      error: 'Validation Error',
      details: err.message,
    });
  }
  
  if (err.name === 'MongoError' && err.code === 11000) {
    return res.status(409).json({
      error: 'Duplicate Entry',
      details: 'A record with this information already exists.',
    });
  }
  
  res.status(err.status || 500).json({
    error: process.env.NODE_ENV === 'production' ? 'Internal Server Error' : err.message,
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack }),
  });
});

// 404 handler
app.use('/api/*', (req, res) => {
  res.status(404).json({
    error: 'API endpoint not found',
    path: req.originalUrl,
    method: req.method,
  });
});

// Serve frontend in production
if (process.env.NODE_ENV === 'production') {
  app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, '../frontend/dist/index.html'));
  });
}

// Graceful shutdown
const gracefulShutdown = async (signal) => {
  console.log(`\n🛑 Received ${signal}. Starting graceful shutdown...`);
  
  try {
    // Close WebSocket connections
    if (screenshotWSS) {
      screenshotWSS.close();
    }
    
    // Close database connection
    await mongoose.connection.close();
    console.log('✅ Database connection closed');
    
    // Close HTTP server
    server.close(() => {
      console.log('✅ HTTP server closed');
      process.exit(0);
    });
    
    // Force exit after 10 seconds
    setTimeout(() => {
      console.error('❌ Forced shutdown after timeout');
      process.exit(1);
    }, 10000);
    
  } catch (error) {
    console.error('❌ Error during shutdown:', error);
    process.exit(1);
  }
};

// Handle shutdown signals
process.on('SIGTERM', () => gracefulShutdown('SIGTERM'));
process.on('SIGINT', () => gracefulShutdown('SIGINT'));

// Handle uncaught exceptions
process.on('uncaughtException', (error) => {
  console.error('❌ Uncaught Exception:', error);
  gracefulShutdown('uncaughtException');
});

// Handle unhandled promise rejections
process.on('unhandledRejection', (reason, promise) => {
  console.error('❌ Unhandled Rejection at:', promise, 'reason:', reason);
  gracefulShutdown('unhandledRejection');
});

// Start server
const PORT = process.env.PORT || 4000;
const startServer = async () => {
  try {
    // Connect to database
    await connectDB();
    
    // Initialize database
    await initializeDatabase();
    
        // Initialize WebSocket servers
    new ScreenshotWebSocketServer(server);
    new WebRTCSignalingServer(server);
    
    // Start HTTP server
    server.listen(PORT, '0.0.0.0', () => {
      console.log(`🚀 LabMonitor backend server running on port ${PORT}`);
      console.log(`📊 Environment: ${process.env.NODE_ENV || 'development'}`);
      console.log(`🔗 Health check: http://localhost:${PORT}/api/health`);
      console.log(`🌐 Screenshot WebSocket: ws://localhost:${PORT}/ws`);
      console.log(`📡 WebRTC Signaling: ws://localhost:${PORT}/webrtc`);
      
      if (process.env.NODE_ENV === 'development') {
        console.log(`📝 API Documentation: http://localhost:${PORT}/api/health`);
      }
    });
    
  } catch (error) {
    console.error('❌ Failed to start server:', error);
    process.exit(1);
  }
};

// Start the server
startServer();

module.exports = { app, server }; 