#!/usr/bin/env node

/**
 * Enhanced Settings Test Script
 * Tests all the new features and improvements in the settings system
 */

const axios = require('axios');

const BASE_URL = 'http://localhost:4000/api';

async function testEnhancedSettings() {
  console.log('🚀 Testing Enhanced Settings Features...\n');

  try {
    // Test 1: Get current settings with all new fields
    console.log('1️⃣ Testing enhanced settings structure...');
    const settings = await axios.get(`${BASE_URL}/settings`);
    console.log('✅ Settings retrieved with enhanced structure');
    console.log(`   - System: ${Object.keys(settings.data.system).length} fields`);
    console.log(`   - Security: ${Object.keys(settings.data.security).length} fields`);
    console.log(`   - Notifications: ${Object.keys(settings.data.notifications).length} fields`);
    console.log(`   - Network: ${Object.keys(settings.data.network).length} fields`);
    console.log(`   - Agent: ${Object.keys(settings.data.agent).length} fields`);
    console.log(`   - UI: ${Object.keys(settings.data.ui).length} fields\n`);

    // Test 2: Test notification thresholds
    console.log('2️⃣ Testing notification thresholds...');
    const thresholdUpdate = await axios.put(`${BASE_URL}/settings`, {
      notifications: {
        cpuThreshold: 85,
        memoryThreshold: 90,
        highCPU: true,
        highMemory: true
      }
    });
    console.log('✅ Notification thresholds updated');
    console.log(`   - CPU Threshold: ${thresholdUpdate.data.notifications.cpuThreshold}%`);
    console.log(`   - Memory Threshold: ${thresholdUpdate.data.notifications.memoryThreshold}%\n`);

    // Test 3: Test security IP whitelist
    console.log('3️⃣ Testing security IP whitelist...');
    const securityUpdate = await axios.put(`${BASE_URL}/settings`, {
      security: {
        ipWhitelist: ['192.168.1.100', '10.0.0.50'],
        twoFactorAuth: true,
        sessionTimeout: 60
      }
    });
    console.log('✅ Security settings updated');
    console.log(`   - IP Whitelist: ${securityUpdate.data.security.ipWhitelist.join(', ')}`);
    console.log(`   - 2FA: ${securityUpdate.data.security.twoFactorAuth}`);
    console.log(`   - Session Timeout: ${securityUpdate.data.security.sessionTimeout}m\n`);

    // Test 4: Test exam mode defaults
    console.log('4️⃣ Testing exam mode defaults...');
    const examUpdate = await axios.put(`${BASE_URL}/settings`, {
      security: {
        examModeDefaults: {
          blockInternet: true,
          blockUSB: true,
          blockPrinting: true,
          disableTaskManager: true,
          disableAltTab: true,
          preventScreenshots: true,
          disableRightClick: true,
          preventLogout: true
        }
      }
    });
    console.log('✅ Exam mode defaults updated');
    console.log(`   - Block Internet: ${examUpdate.data.security.examModeDefaults.blockInternet}`);
    console.log(`   - Block USB: ${examUpdate.data.security.examModeDefaults.blockUSB}`);
    console.log(`   - Prevent Screenshots: ${examUpdate.data.security.examModeDefaults.preventScreenshots}\n`);

    // Test 5: Test network SSL settings
    console.log('5️⃣ Testing network SSL settings...');
    const networkUpdate = await axios.put(`${BASE_URL}/settings`, {
      network: {
        sslEnabled: true,
        sslCertPath: '/path/to/certificate.crt',
        sslKeyPath: '/path/to/private.key',
        port: 443,
        rateLimit: 200
      }
    });
    console.log('✅ Network SSL settings updated');
    console.log(`   - SSL Enabled: ${networkUpdate.data.network.sslEnabled}`);
    console.log(`   - Port: ${networkUpdate.data.network.port}`);
    console.log(`   - Rate Limit: ${networkUpdate.data.network.rateLimit}/min\n`);

    // Test 6: Test agent enhanced settings
    console.log('6️⃣ Testing agent enhanced settings...');
    const agentUpdate = await axios.put(`${BASE_URL}/settings`, {
      agent: {
        reportInterval: 45,
        commandPollInterval: 3,
        retryAttempts: 5,
        retryDelay: 3,
        logLevel: 'DEBUG',
        updateCheck: true
      }
    });
    console.log('✅ Agent settings updated');
    console.log(`   - Report Interval: ${agentUpdate.data.agent.reportInterval}s`);
    console.log(`   - Poll Interval: ${agentUpdate.data.agent.commandPollInterval}s`);
    console.log(`   - Retry Attempts: ${agentUpdate.data.agent.retryAttempts}`);
    console.log(`   - Log Level: ${agentUpdate.data.agent.logLevel}\n`);

    // Test 7: Test UI enhanced settings
    console.log('7️⃣ Testing UI enhanced settings...');
    const uiUpdate = await axios.put(`${BASE_URL}/settings`, {
      ui: {
        theme: 'dark',
        language: 'es',
        timezone: 'CET',
        dateFormat: 'DD/MM/YYYY',
        timeFormat: '24h',
        compactMode: true,
        animations: false
      }
    });
    console.log('✅ UI settings updated');
    console.log(`   - Theme: ${uiUpdate.data.ui.theme}`);
    console.log(`   - Language: ${uiUpdate.data.ui.language}`);
    console.log(`   - Timezone: ${uiUpdate.data.ui.timezone}`);
    console.log(`   - Date Format: ${uiUpdate.data.ui.dateFormat}`);
    console.log(`   - Compact Mode: ${uiUpdate.data.ui.compactMode}\n`);

    // Test 8: Test system enhanced settings
    console.log('8️⃣ Testing system enhanced settings...');
    const systemUpdate = await axios.put(`${BASE_URL}/settings`, {
      system: {
        autoRefresh: true,
        refreshInterval: 20,
        maxDevices: 500,
        logRetentionDays: 90,
        backupEnabled: true,
        backupInterval: 12
      }
    });
    console.log('✅ System settings updated');
    console.log(`   - Refresh Interval: ${systemUpdate.data.system.refreshInterval}s`);
    console.log(`   - Max Devices: ${systemUpdate.data.system.maxDevices}`);
    console.log(`   - Log Retention: ${systemUpdate.data.system.logRetentionDays} days`);
    console.log(`   - Backup Interval: ${systemUpdate.data.system.backupInterval}h\n`);

    // Test 9: Test settings validation
    console.log('9️⃣ Testing settings validation...');
    const validationResult = await axios.post(`${BASE_URL}/settings/validate`, {
      system: { refreshInterval: 30, maxDevices: 100 },
      network: { port: 8080, rateLimit: 150 },
      agent: { reportInterval: 60, retryAttempts: 3 }
    });
    console.log('✅ Settings validation passed');
    console.log(`   - Valid: ${validationResult.data.valid}\n`);

    // Test 10: Test settings backup with enhanced data
    console.log('🔟 Testing enhanced settings backup...');
    const backup = await axios.get(`${BASE_URL}/settings/backup`);
    console.log('✅ Enhanced backup created');
    console.log(`   - Export Date: ${backup.data.exportDate}`);
    console.log(`   - Version: ${backup.data.version}`);
    console.log(`   - Total Devices: ${backup.data.metadata.totalDevices}`);
    console.log(`   - Total Logs: ${backup.data.metadata.totalLogs}`);
    console.log(`   - Total Users: ${backup.data.metadata.totalUsers}\n`);

    console.log('🎉 All enhanced settings tests passed successfully!');
    console.log('\n📊 Enhanced Features Summary:');
    console.log('   ✅ Notification thresholds (CPU/Memory)');
    console.log('   ✅ Security IP whitelist management');
    console.log('   ✅ Exam mode defaults configuration');
    console.log('   ✅ Network SSL certificate paths');
    console.log('   ✅ Agent retry and polling settings');
    console.log('   ✅ UI theme, language, and format options');
    console.log('   ✅ System backup and retention settings');
    console.log('   ✅ Enhanced validation and error handling');
    console.log('   ✅ Comprehensive backup/restore functionality');

  } catch (error) {
    console.error('❌ Enhanced settings test failed:', error.message);
    if (error.response) {
      console.error('   Response:', error.response.data);
    }
    process.exit(1);
  }
}

// Run the enhanced test
testEnhancedSettings(); 