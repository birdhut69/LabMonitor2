const axios = require('axios');

const BASE_URL = 'http://127.0.0.1:4000/api';

async function testAgentStatus() {
  console.log('🔍 Testing Agent Status and Command Processing...\n');

  try {
    // 1. Get all devices
    console.log('1. Fetching devices...');
    const devicesResponse = await axios.get(`${BASE_URL}/devices`);
    const devices = devicesResponse.data;
    
    if (devices.length === 0) {
      console.log('❌ No devices found.');
      return;
    }
    
    console.log(`✅ Found ${devices.length} device(s)`);
    
    // 2. Find online devices
    const onlineDevices = devices.filter(d => d.isOnline);
    console.log(`✅ Found ${onlineDevices.length} online device(s)`);
    
    if (onlineDevices.length === 0) {
      console.log('❌ No online devices found.');
      return;
    }
    
    // 3. Check each online device
    for (const device of onlineDevices) {
      console.log(`\n📱 Device: ${device.name} (${device.ip})`);
      console.log(`   ID: ${device._id}`);
      console.log(`   Last Seen: ${device.lastSeen ? new Date(device.lastSeen).toLocaleString() : 'Never'}`);
      console.log(`   Status: ${device.status}`);
      console.log(`   CPU: ${device.cpu || 'N/A'}%`);
      console.log(`   Memory: ${device.memory || 'N/A'}%`);
      console.log(`   Blocklist: ${device.blocklist ? device.blocklist.join(', ') : 'None'}`);
      console.log(`   Process List: ${device.procList ? device.procList.join(', ') : 'None'}`);
      
      // 4. Check pending commands
      try {
        const commandsResponse = await axios.get(`${BASE_URL}/devices/${device._id}/commands`);
        const commands = commandsResponse.data.commands;
        console.log(`   Pending Commands: ${commands.length}`);
        
        if (commands.length > 0) {
          commands.forEach(cmd => {
            console.log(`     - ${cmd.command}: ${JSON.stringify(cmd.params)}`);
          });
        }
      } catch (error) {
        console.log(`   ❌ Error checking commands: ${error.message}`);
      }
      
      // 5. Send a simple test command
      console.log(`   Sending test command...`);
      try {
        const testResponse = await axios.post(`${BASE_URL}/devices/${device._id}/show_message`, {
          message: 'Test message from LabMonitor'
        });
        
        if (testResponse.data.success) {
          console.log(`   ✅ Test command sent successfully`);
        } else {
          console.log(`   ❌ Test command failed`);
        }
      } catch (error) {
        console.log(`   ❌ Error sending test command: ${error.message}`);
      }
    }
    
    console.log('\n🎉 Agent status test completed!');
    console.log('\n📝 If commands are not being processed:');
    console.log('   1. Check if the agent is running on the target devices');
    console.log('   2. Verify the agent has proper permissions (admin/root)');
    console.log('   3. Check agent console for error messages');
    console.log('   4. Verify network connectivity between agent and backend');
    
  } catch (error) {
    console.error('❌ Test failed:', error.response ? error.response.data : error.message);
  }
}

// Run the test
testAgentStatus(); 