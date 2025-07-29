const axios = require('axios');

const BASE_URL = 'http://127.0.0.1:4000/api';

async function testWebsiteBlockingDetailed() {
  console.log('🔍 Detailed Website Blocking Test...\n');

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
    
    // 2. Find an online device
    const onlineDevice = devices.find(d => d.isOnline);
    if (!onlineDevice) {
      console.log('❌ No online devices found.');
      return;
    }
    
    console.log(`✅ Using online device: ${onlineDevice.name} (${onlineDevice.ip})`);
    console.log(`   Device ID: ${onlineDevice._id}`);
    console.log(`   Current blocklist: ${onlineDevice.blocklist ? onlineDevice.blocklist.join(', ') : 'None'}`);
    
    // 3. Test individual device website blocking
    console.log('\n2. Testing individual device website blocking...');
    const testBlocklist = ['facebook.com', 'youtube.com', 'twitter.com'];
    
    console.log(`   Sending blocklist: ${testBlocklist.join(', ')}`);
    
    const blockResponse = await axios.post(`${BASE_URL}/devices/${onlineDevice._id}/block_websites`, {
      blocklist: testBlocklist
    });
    
    if (blockResponse.data.success) {
      console.log('✅ Website blocking command sent successfully');
      console.log(`   Command ID: ${blockResponse.data.command._id}`);
    } else {
      console.log('❌ Failed to send website blocking command');
      return;
    }
    
    // 4. Wait and check device status multiple times
    console.log('\n3. Monitoring device status updates...');
    
    for (let i = 1; i <= 5; i++) {
      console.log(`   Check ${i}/5: Waiting ${i * 2} seconds...`);
      await new Promise(resolve => setTimeout(resolve, i * 2000));
      
      try {
        const updatedDevicesResponse = await axios.get(`${BASE_URL}/devices`);
        const updatedDevices = updatedDevicesResponse.data;
        const updatedDevice = updatedDevices.find(d => d._id === onlineDevice._id);
        
        if (updatedDevice) {
          console.log(`   ✅ Device blocklist: ${updatedDevice.blocklist ? updatedDevice.blocklist.join(', ') : 'None'}`);
          console.log(`   ✅ Device processes: ${updatedDevice.procList ? updatedDevice.procList.join(', ') : 'None'}`);
        }
      } catch (error) {
        console.log(`   ❌ Error checking device status: ${error.message}`);
      }
    }
    
    // 5. Check command status
    console.log('\n4. Checking command status...');
    try {
      const commandsResponse = await axios.get(`${BASE_URL}/devices/${onlineDevice._id}/commands`);
      const commands = commandsResponse.data.commands;
      
      console.log(`   Found ${commands.length} pending commands`);
      commands.forEach(cmd => {
        console.log(`   - Command: ${cmd.command}, Status: ${cmd.status}, Params: ${JSON.stringify(cmd.params)}`);
      });
    } catch (error) {
      console.log(`   ❌ Error checking commands: ${error.message}`);
    }
    
    // 6. Test unblock websites
    console.log('\n5. Testing unblock websites...');
    try {
      const unblockResponse = await axios.post(`${BASE_URL}/devices/${onlineDevice._id}/unblock_websites`, {});
      
      if (unblockResponse.data.success) {
        console.log('✅ Unblock websites command sent successfully');
        console.log(`   Command ID: ${unblockResponse.data.command._id}`);
      } else {
        console.log('❌ Failed to send unblock websites command');
      }
    } catch (error) {
      console.log(`   ❌ Error sending unblock command: ${error.message}`);
    }
    
    // 7. Final status check
    console.log('\n6. Final status check...');
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    try {
      const finalDevicesResponse = await axios.get(`${BASE_URL}/devices`);
      const finalDevices = finalDevicesResponse.data;
      const finalDevice = finalDevices.find(d => d._id === onlineDevice._id);
      
      if (finalDevice) {
        console.log(`   ✅ Final blocklist: ${finalDevice.blocklist ? finalDevice.blocklist.join(', ') : 'None'}`);
      }
    } catch (error) {
      console.log(`   ❌ Error in final check: ${error.message}`);
    }
    
    console.log('\n🎉 Detailed test completed!');
    console.log('\n📝 Debugging tips:');
    console.log('   1. Check agent console for detailed logs');
    console.log('   2. Verify agent is running with proper permissions');
    console.log('   3. Check if hosts file is being modified');
    console.log('   4. Verify DNS cache is being flushed');
    
  } catch (error) {
    console.error('❌ Test failed:', error.response ? error.response.data : error.message);
  }
}

// Run the test
testWebsiteBlockingDetailed(); 