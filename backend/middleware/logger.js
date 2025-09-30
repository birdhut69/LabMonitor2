const winston = require('winston');
const path = require('path');

// Define log levels
const logLevels = {
  error: 0,
  warn: 1,
  info: 2,
  http: 3,
  debug: 4,
};

// Define log colors
const logColors = {
  error: 'red',
  warn: 'yellow',
  info: 'green',
  http: 'magenta',
  debug: 'white',
};

winston.addColors(logColors);

// Define log format
const logFormat = winston.format.combine(
  winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss:ms' }),
  winston.format.colorize({ all: true }),
  winston.format.printf(
    (info) => `${info.timestamp} ${info.level}: ${info.message}`,
  ),
);

// Define log format for files (without colors)
const fileLogFormat = winston.format.combine(
  winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss:ms' }),
  winston.format.json(),
);

// Define transports
const transports = [
  // Console transport
  new winston.transports.Console({
    format: logFormat,
  }),
  
  // File transport for errors
  new winston.transports.File({
    filename: path.join(__dirname, '../logs/error.log'),
    level: 'error',
    format: fileLogFormat,
    maxsize: 5242880, // 5MB
    maxFiles: 5,
  }),
  
  // File transport for all logs
  new winston.transports.File({
    filename: path.join(__dirname, '../logs/combined.log'),
    format: fileLogFormat,
    maxsize: 5242880, // 5MB
    maxFiles: 5,
  }),
  
  // File transport for HTTP logs
  new winston.transports.File({
    filename: path.join(__dirname, '../logs/http.log'),
    level: 'http',
    format: fileLogFormat,
    maxsize: 5242880, // 5MB
    maxFiles: 3,
  }),
];

// Create logger
const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  levels: logLevels,
  transports,
  exceptionHandlers: [
    new winston.transports.File({ 
      filename: path.join(__dirname, '../logs/exceptions.log'),
      format: fileLogFormat,
    }),
  ],
  rejectionHandlers: [
    new winston.transports.File({ 
      filename: path.join(__dirname, '../logs/rejections.log'),
      format: fileLogFormat,
    }),
  ],
});

// Security audit logger
const securityLogger = winston.createLogger({
  level: 'info',
  format: fileLogFormat,
  transports: [
    new winston.transports.File({
      filename: path.join(__dirname, '../logs/security.log'),
      maxsize: 10485760, // 10MB
      maxFiles: 10,
    }),
  ],
});

// Performance logger
const performanceLogger = winston.createLogger({
  level: 'info',
  format: fileLogFormat,
  transports: [
    new winston.transports.File({
      filename: path.join(__dirname, '../logs/performance.log'),
      maxsize: 5242880, // 5MB
      maxFiles: 5,
    }),
  ],
});

// Database logger
const databaseLogger = winston.createLogger({
  level: 'info',
  format: fileLogFormat,
  transports: [
    new winston.transports.File({
      filename: path.join(__dirname, '../logs/database.log'),
      maxsize: 5242880, // 5MB
      maxFiles: 5,
    }),
  ],
});

// Express middleware for logging HTTP requests
const httpLoggerMiddleware = (req, res, next) => {
  const start = Date.now();
  
  res.on('finish', () => {
    const duration = Date.now() - start;
    const logData = {
      method: req.method,
      url: req.originalUrl,
      status: res.statusCode,
      duration: `${duration}ms`,
      userAgent: req.get('User-Agent'),
      ip: req.ip || req.connection.remoteAddress,
      userId: req.user?.id || 'anonymous',
      timestamp: new Date().toISOString(),
    };
    
    // Log to different levels based on status code
    if (res.statusCode >= 500) {
      logger.error('HTTP Request Error', logData);
    } else if (res.statusCode >= 400) {
      logger.warn('HTTP Request Warning', logData);
    } else {
      logger.http('HTTP Request', logData);
    }
    
    // Log slow requests
    if (duration > 1000) {
      performanceLogger.warn('Slow HTTP Request', {
        ...logData,
        type: 'slow_request',
      });
    }
  });
  
  next();
};

// Security event logger
const logSecurityEvent = (event, details, req = null) => {
  const securityEvent = {
    event,
    details,
    timestamp: new Date().toISOString(),
    ip: req?.ip || req?.connection?.remoteAddress || 'unknown',
    userAgent: req?.get('User-Agent') || 'unknown',
    userId: req?.user?.id || 'anonymous',
    sessionId: req?.sessionID || 'unknown',
  };
  
  securityLogger.warn('Security Event', securityEvent);
  logger.warn(`Security Event: ${event}`, securityEvent);
};

// Database operation logger
const logDatabaseOperation = (operation, collection, duration, status = 'success', error = null) => {
  const logData = {
    operation,
    collection,
    duration: `${duration}ms`,
    status,
    error: error?.message || null,
    timestamp: new Date().toISOString(),
  };
  
  if (status === 'error') {
    databaseLogger.error('Database Operation Failed', logData);
    logger.error(`Database ${operation} failed on ${collection}`, logData);
  } else {
    databaseLogger.info('Database Operation', logData);
    
    // Log slow database operations
    if (duration > 100) {
      performanceLogger.warn('Slow Database Operation', {
        ...logData,
        type: 'slow_database_operation',
      });
    }
  }
};

// WebSocket logger
const logWebSocketEvent = (event, data, connectionId = null) => {
  const logData = {
    event,
    data: typeof data === 'object' ? JSON.stringify(data) : data,
    connectionId,
    timestamp: new Date().toISOString(),
  };
  
  logger.info(`WebSocket ${event}`, logData);
};

// Performance monitoring
const logPerformanceMetric = (metric, value, unit = '', tags = {}) => {
  const performanceData = {
    metric,
    value,
    unit,
    tags,
    timestamp: new Date().toISOString(),
  };
  
  performanceLogger.info('Performance Metric', performanceData);
  
  // Log critical performance issues
  if (metric === 'memory_usage' && value > 90) {
    logger.warn('High Memory Usage Detected', performanceData);
  }
  
  if (metric === 'cpu_usage' && value > 80) {
    logger.warn('High CPU Usage Detected', performanceData);
  }
};

// Error with context logger
const logError = (error, context = {}) => {
  const errorData = {
    message: error.message,
    stack: error.stack,
    name: error.name,
    context,
    timestamp: new Date().toISOString(),
  };
  
  logger.error('Application Error', errorData);
};

// User activity logger
const logUserActivity = (userId, action, details = {}, req = null) => {
  const activityData = {
    userId,
    action,
    details,
    ip: req?.ip || req?.connection?.remoteAddress || 'unknown',
    userAgent: req?.get('User-Agent') || 'unknown',
    timestamp: new Date().toISOString(),
  };
  
  logger.info('User Activity', activityData);
  
  // Log privileged actions to security log
  const privilegedActions = ['user_create', 'user_delete', 'permission_change', 'system_setting_change'];
  if (privilegedActions.includes(action)) {
    securityLogger.info('Privileged User Activity', activityData);
  }
};

module.exports = {
  logger,
  securityLogger,
  performanceLogger,
  databaseLogger,
  httpLoggerMiddleware,
  logSecurityEvent,
  logDatabaseOperation,
  logWebSocketEvent,
  logPerformanceMetric,
  logError,
  logUserActivity,
};
