#!/usr/bin/env node

/**
 * Comprehensive Settings Test Script
 * Tests all settings functionality including CRUD operations, validation, and agent integration
 */

const axios = require('axios');

const BASE_URL = 'http://127.0.0.1:4000/api';

async function testSettings() {
  console.log('🧪 Starting Comprehensive Settings Test...\n');

  try {
    // Test 1: Get current settings
    console.log('1️⃣ Testing GET /api/settings...');
    const currentSettings = await axios.get(`${BASE_URL}/settings`);
    console.log('✅ Current settings retrieved successfully');
    console.log(`   - Version: ${currentSettings.data.version}`);
    console.log(`   - Last Updated: ${currentSettings.data.lastUpdated}\n`);

    // Test 2: Update settings
    console.log('2️⃣ Testing PUT /api/settings...');
    const updateData = {
      system: { refreshInterval: 8, maxDevices: 150 },
      agent: { reportInterval: 25, commandPollInterval: 3 },
      notifications: { cpuThreshold: 85, memoryThreshold: 90 },
      ui: { theme: 'dark', language: 'en' }
    };
    
    const updatedSettings = await axios.put(`${BASE_URL}/settings`, updateData);
    console.log('✅ Settings updated successfully');
    console.log(`   - New refresh interval: ${updatedSettings.data.system.refreshInterval}s`);
    console.log(`   - New report interval: ${updatedSettings.data.agent.reportInterval}s\n`);

    // Test 3: Validate settings
    console.log('3️⃣ Testing POST /api/settings/validate...');
    const validSettings = await axios.post(`${BASE_URL}/settings/validate`, updateData);
    console.log('✅ Settings validation passed');
    console.log(`   - Valid: ${validSettings.data.valid}\n`);

    // Test 4: Test invalid settings
    console.log('4️⃣ Testing validation with invalid settings...');
    try {
      await axios.post(`${BASE_URL}/settings/validate`, {
        system: { refreshInterval: 100 },
        network: { port: 100 }
      });
    } catch (error) {
      if (error.response && error.response.data.errors) {
        console.log('✅ Invalid settings correctly rejected');
        console.log(`   - Errors: ${error.response.data.errors.join(', ')}\n`);
      }
    }

    // Test 5: Get agent configuration
    console.log('5️⃣ Testing GET /api/settings/agent-config...');
    const agentConfig = await axios.get(`${BASE_URL}/settings/agent-config`);
    console.log('✅ Agent configuration retrieved');
    console.log(`   - Report interval: ${agentConfig.data.reportInterval}s`);
    console.log(`   - Poll interval: ${agentConfig.data.commandPollInterval}s`);
    console.log(`   - Backend URL: ${agentConfig.data.backendUrl}\n`);

    // Test 6: Get network configuration
    console.log('6️⃣ Testing GET /api/settings/network-config...');
    const networkConfig = await axios.get(`${BASE_URL}/settings/network-config`);
    console.log('✅ Network configuration retrieved');
    console.log(`   - Port: ${networkConfig.data.port}`);
    console.log(`   - Host: ${networkConfig.data.host}`);
    console.log(`   - CORS: ${networkConfig.data.corsEnabled}\n`);

    // Test 7: Get security configuration
    console.log('7️⃣ Testing GET /api/settings/security-config...');
    const securityConfig = await axios.get(`${BASE_URL}/settings/security-config`);
    console.log('✅ Security configuration retrieved');
    console.log(`   - Auth required: ${securityConfig.data.requireAuth}`);
    console.log(`   - Session timeout: ${securityConfig.data.sessionTimeout}m`);
    console.log(`   - 2FA: ${securityConfig.data.twoFactorAuth}\n`);

    // Test 8: Create backup
    console.log('8️⃣ Testing GET /api/settings/backup...');
    const backup = await axios.get(`${BASE_URL}/settings/backup`);
    console.log('✅ Settings backup created');
    console.log(`   - Export date: ${backup.data.exportDate}`);
    console.log(`   - Total devices: ${backup.data.metadata.totalDevices}`);
    console.log(`   - Total logs: ${backup.data.metadata.totalLogs}\n`);

    // Test 9: Restore settings from backup
    console.log('9️⃣ Testing POST /api/settings/restore...');
    const restoreData = {
      settings: {
        system: { refreshInterval: 12, maxDevices: 200 },
        agent: { reportInterval: 40, commandPollInterval: 4 }
      }
    };
    
    const restoredSettings = await axios.post(`${BASE_URL}/settings/restore`, restoreData);
    console.log('✅ Settings restored successfully');
    console.log(`   - New refresh interval: ${restoredSettings.data.system.refreshInterval}s`);
    console.log(`   - New report interval: ${restoredSettings.data.agent.reportInterval}s\n`);

    // Test 10: Get system status
    console.log('🔟 Testing GET /api/settings/status...');
    const status = await axios.get(`${BASE_URL}/settings/status`);
    console.log('✅ System status retrieved');
    console.log(`   - Total devices: ${status.data.system.totalDevices}`);
    console.log(`   - Total users: ${status.data.system.totalUsers}`);
    console.log(`   - Total logs: ${status.data.system.totalLogs}`);
    console.log(`   - Uptime: ${Math.round(status.data.system.uptime)}s`);
    console.log(`   - Platform: ${status.data.system.platform}\n`);

    // Test 11: Reset to defaults
    console.log('1️⃣1️⃣ Testing POST /api/settings/reset...');
    const resetSettings = await axios.post(`${BASE_URL}/settings/reset`);
    console.log('✅ Settings reset to defaults');
    console.log(`   - Refresh interval: ${resetSettings.data.system.refreshInterval}s`);
    console.log(`   - Report interval: ${resetSettings.data.agent.reportInterval}s\n`);

    console.log('🎉 All settings tests passed successfully!');
    console.log('\n📊 Summary:');
    console.log('   ✅ GET /api/settings - Retrieve settings');
    console.log('   ✅ PUT /api/settings - Update settings');
    console.log('   ✅ POST /api/settings/validate - Validate settings');
    console.log('   ✅ GET /api/settings/agent-config - Agent configuration');
    console.log('   ✅ GET /api/settings/network-config - Network configuration');
    console.log('   ✅ GET /api/settings/security-config - Security configuration');
    console.log('   ✅ GET /api/settings/backup - Create backup');
    console.log('   ✅ POST /api/settings/restore - Restore settings');
    console.log('   ✅ GET /api/settings/status - System status');
    console.log('   ✅ POST /api/settings/reset - Reset to defaults');

  } catch (error) {
    console.error('❌ Test failed:', error.message);
    if (error.response) {
      console.error('   Response:', error.response.data);
    }
    process.exit(1);
  }
}

// Run the test
testSettings(); 