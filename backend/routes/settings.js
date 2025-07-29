const express = require('express');
const router = express.Router();
const Settings = require('../models/Settings');
const Log = require('../models/Log');

// GET /api/settings - Get all settings
router.get('/', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    res.json(settings);
  } catch (error) {
    console.error('Error fetching settings:', error);
    res.status(500).json({ error: 'Failed to fetch settings' });
  }
});

// PUT /api/settings - Update settings
router.put('/', async (req, res) => {
  try {
    const updates = req.body;
    const settings = await Settings.updateSettings(updates);
    
    // Log the settings update
    await Log.create({
      type: 'settings',
      message: 'System settings updated',
      details: {
        updatedSections: Object.keys(updates),
        timestamp: new Date().toISOString()
      }
    });
    
    res.json(settings);
  } catch (error) {
    console.error('Error updating settings:', error);
    res.status(500).json({ error: 'Failed to update settings' });
  }
});

// POST /api/settings/reset - Reset settings to defaults
router.post('/reset', async (req, res) => {
  try {
    // Delete all existing settings
    await Settings.deleteMany({});
    
    // Create new default settings
    const settings = new Settings();
    settings.lastUpdated = new Date();
    await settings.save();
    
    // Log the reset
    await Log.create({
      type: 'settings',
      message: 'System settings reset to defaults',
      details: {
        action: 'reset_to_defaults',
        timestamp: new Date().toISOString()
      }
    });
    
    res.json(settings);
  } catch (error) {
    console.error('Error resetting settings:', error);
    res.status(500).json({ error: 'Failed to reset settings' });
  }
});

// GET /api/settings/backup - Export settings backup
router.get('/backup', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    const backup = {
      settings: settings.toObject(),
      exportDate: new Date().toISOString(),
      version: settings.version,
      metadata: {
        totalDevices: await require('../models/Device').countDocuments(),
        totalLogs: await Log.countDocuments(),
        totalUsers: await require('../models/User').countDocuments()
      }
    };
    
    res.json(backup);
  } catch (error) {
    console.error('Error creating backup:', error);
    res.status(500).json({ error: 'Failed to create backup' });
  }
});

// POST /api/settings/restore - Restore settings from backup
router.post('/restore', async (req, res) => {
  try {
    const { settings: backupSettings } = req.body;
    
    if (!backupSettings) {
      return res.status(400).json({ error: 'No settings data provided' });
    }
    
    const settings = await Settings.updateSettings(backupSettings);
    
    // Log the restore
    await Log.create({
      type: 'settings',
      message: 'System settings restored from backup',
      details: {
        action: 'restore_from_backup',
        backupVersion: backupSettings.version,
        timestamp: new Date().toISOString()
      }
    });
    
    res.json(settings);
  } catch (error) {
    console.error('Error restoring settings:', error);
    res.status(500).json({ error: 'Failed to restore settings' });
  }
});

// GET /api/settings/agent-config - Get agent configuration
router.get('/agent-config', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    const agentConfig = {
      backendUrl: settings.agent.defaultBackendUrl,
      reportInterval: settings.agent.reportInterval,
      commandPollInterval: settings.agent.commandPollInterval,
      retryAttempts: settings.agent.retryAttempts,
      retryDelay: settings.agent.retryDelay,
      logLevel: settings.agent.logLevel,
      version: settings.version
    };
    
    res.json(agentConfig);
  } catch (error) {
    console.error('Error fetching agent config:', error);
    res.status(500).json({ error: 'Failed to fetch agent configuration' });
  }
});

// GET /api/settings/network-config - Get network configuration
router.get('/network-config', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    const networkConfig = {
      port: settings.network.port,
      host: settings.network.host,
      corsEnabled: settings.network.corsEnabled,
      rateLimit: settings.network.rateLimit,
      timeout: settings.network.timeout,
      sslEnabled: settings.network.sslEnabled
    };
    
    res.json(networkConfig);
  } catch (error) {
    console.error('Error fetching network config:', error);
    res.status(500).json({ error: 'Failed to fetch network configuration' });
  }
});

// GET /api/settings/security-config - Get security configuration
router.get('/security-config', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    const securityConfig = {
      requireAuth: settings.security.requireAuth,
      sessionTimeout: settings.security.sessionTimeout,
      maxLoginAttempts: settings.security.maxLoginAttempts,
      passwordPolicy: settings.security.passwordPolicy,
      twoFactorAuth: settings.security.twoFactorAuth,
      ipWhitelist: settings.security.ipWhitelist,
      examModeDefaults: settings.security.examModeDefaults
    };
    
    res.json(securityConfig);
  } catch (error) {
    console.error('Error fetching security config:', error);
    res.status(500).json({ error: 'Failed to fetch security configuration' });
  }
});

// POST /api/settings/validate - Validate settings
router.post('/validate', async (req, res) => {
  try {
    const settings = req.body;
    const errors = [];
    
    // Validate system settings
    if (settings.system) {
      if (settings.system.refreshInterval < 1 || settings.system.refreshInterval > 60) {
        errors.push('Refresh interval must be between 1 and 60 seconds');
      }
      if (settings.system.maxDevices < 1 || settings.system.maxDevices > 1000) {
        errors.push('Max devices must be between 1 and 1000');
      }
    }
    
    // Validate network settings
    if (settings.network) {
      if (settings.network.port < 1024 || settings.network.port > 65535) {
        errors.push('Port must be between 1024 and 65535');
      }
      if (settings.network.rateLimit < 10 || settings.network.rateLimit > 1000) {
        errors.push('Rate limit must be between 10 and 1000');
      }
    }
    
    // Validate agent settings
    if (settings.agent) {
      if (settings.agent.reportInterval < 5 || settings.agent.reportInterval > 300) {
        errors.push('Report interval must be between 5 and 300 seconds');
      }
      if (settings.agent.retryAttempts < 1 || settings.agent.retryAttempts > 10) {
        errors.push('Retry attempts must be between 1 and 10');
      }
    }
    
    if (errors.length > 0) {
      return res.status(400).json({ errors });
    }
    
    res.json({ valid: true, message: 'Settings are valid' });
  } catch (error) {
    console.error('Error validating settings:', error);
    res.status(500).json({ error: 'Failed to validate settings' });
  }
});

// GET /api/settings/status - Get system status and settings summary
router.get('/status', async (req, res) => {
  try {
    const settings = await Settings.getSettings();
    const Device = require('../models/Device');
    const User = require('../models/User');
    
    const [deviceCount, userCount, logCount] = await Promise.all([
      Device.countDocuments(),
      User.countDocuments(),
      Log.countDocuments()
    ]);
    
    const status = {
      settings: {
        version: settings.version,
        lastUpdated: settings.lastUpdated,
        system: {
          autoRefresh: settings.system.autoRefresh,
          refreshInterval: settings.system.refreshInterval,
          maxDevices: settings.system.maxDevices
        },
        security: {
          requireAuth: settings.security.requireAuth,
          sessionTimeout: settings.security.sessionTimeout,
          twoFactorAuth: settings.security.twoFactorAuth
        },
        network: {
          port: settings.network.port,
          host: settings.network.host,
          sslEnabled: settings.network.sslEnabled
        }
      },
      system: {
        totalDevices: deviceCount,
        totalUsers: userCount,
        totalLogs: logCount,
        uptime: process.uptime(),
        memoryUsage: process.memoryUsage(),
        nodeVersion: process.version,
        platform: process.platform
      }
    };
    
    res.json(status);
  } catch (error) {
    console.error('Error fetching system status:', error);
    res.status(500).json({ error: 'Failed to fetch system status' });
  }
});

module.exports = router; 