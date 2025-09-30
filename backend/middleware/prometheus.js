const prometheus = require('prom-client');

// Create a Registry which registers the metrics
const register = new prometheus.Registry();

// Add a default label which is added to all metrics
register.setDefaultLabels({
  app: 'labmonitor-backend'
});

// Enable the collection of default metrics
prometheus.collectDefaultMetrics({ register });

// Create custom metrics
const httpRequestsTotal = new prometheus.Counter({
  name: 'http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'route', 'status_code'],
  registers: [register]
});

const httpRequestDuration = new prometheus.Histogram({
  name: 'http_request_duration_seconds',
  help: 'Duration of HTTP requests in seconds',
  labelNames: ['method', 'route', 'status_code'],
  buckets: [0.1, 0.3, 0.5, 0.7, 1, 3, 5, 7, 10],
  registers: [register]
});

const websocketConnectionsActive = new prometheus.Gauge({
  name: 'websocket_connections_active',
  help: 'Number of active WebSocket connections',
  registers: [register]
});

const websocketMessagesTotal = new prometheus.Counter({
  name: 'websocket_messages_total',
  help: 'Total number of WebSocket messages',
  labelNames: ['type', 'direction'],
  registers: [register]
});

const deviceConnectionsActive = new prometheus.Gauge({
  name: 'device_connections_active',
  help: 'Number of active device connections',
  registers: [register]
});

const screenViewingSessions = new prometheus.Gauge({
  name: 'screen_viewing_sessions_active',
  help: 'Number of active screen viewing sessions',
  registers: [register]
});

const examModeDevices = new prometheus.Gauge({
  name: 'exam_mode_devices_active',
  help: 'Number of devices in exam mode',
  registers: [register]
});

const databaseOperationsTotal = new prometheus.Counter({
  name: 'database_operations_total',
  help: 'Total number of database operations',
  labelNames: ['operation', 'collection', 'status'],
  registers: [register]
});

const databaseOperationDuration = new prometheus.Histogram({
  name: 'database_operation_duration_seconds',
  help: 'Duration of database operations in seconds',
  labelNames: ['operation', 'collection'],
  buckets: [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1, 5],
  registers: [register]
});

// Middleware to collect HTTP metrics
const httpMetricsMiddleware = (req, res, next) => {
  const start = Date.now();
  
  res.on('finish', () => {
    const duration = (Date.now() - start) / 1000;
    const route = req.route ? req.route.path : req.path;
    
    httpRequestsTotal.inc({
      method: req.method,
      route: route,
      status_code: res.statusCode
    });
    
    httpRequestDuration.observe({
      method: req.method,
      route: route,
      status_code: res.statusCode
    }, duration);
  });
  
  next();
};

// Function to increment WebSocket metrics
const incrementWebSocketConnections = () => {
  websocketConnectionsActive.inc();
};

const decrementWebSocketConnections = () => {
  websocketConnectionsActive.dec();
};

const incrementWebSocketMessages = (type, direction) => {
  websocketMessagesTotal.inc({ type, direction });
};

// Function to update device metrics
const updateDeviceConnections = (count) => {
  deviceConnectionsActive.set(count);
};

const updateScreenViewingSessions = (count) => {
  screenViewingSessions.set(count);
};

const updateExamModeDevices = (count) => {
  examModeDevices.set(count);
};

// Function to record database metrics
const recordDatabaseOperation = (operation, collection, status, duration) => {
  databaseOperationsTotal.inc({ operation, collection, status });
  databaseOperationDuration.observe({ operation, collection }, duration);
};

// Health check metrics
const healthCheckStatus = new prometheus.Gauge({
  name: 'health_check_status',
  help: 'Status of health checks (1 = healthy, 0 = unhealthy)',
  labelNames: ['component'],
  registers: [register]
});

const updateHealthStatus = (component, status) => {
  healthCheckStatus.set({ component }, status ? 1 : 0);
};

module.exports = {
  register,
  httpMetricsMiddleware,
  incrementWebSocketConnections,
  decrementWebSocketConnections,
  incrementWebSocketMessages,
  updateDeviceConnections,
  updateScreenViewingSessions,
  updateExamModeDevices,
  recordDatabaseOperation,
  updateHealthStatus,
  metrics: {
    httpRequestsTotal,
    httpRequestDuration,
    websocketConnectionsActive,
    websocketMessagesTotal,
    deviceConnectionsActive,
    screenViewingSessions,
    examModeDevices,
    databaseOperationsTotal,
    databaseOperationDuration,
    healthCheckStatus
  }
};
