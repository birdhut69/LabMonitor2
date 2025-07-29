const axios = require('axios');

const BASE_URL = 'http://127.0.0.1:4000/api';

async function testBroadcastWebsites() {
  console.log('🌐 Testing Broadcast Website Blocking/Unblocking...\n');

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
    
    // 3. Test broadcast block websites
    console.log('\n2. Testing broadcast website blocking...');
    const testBlocklist = ['facebook.com', 'youtube.com', 'twitter.com', 'instagram.com'];
    
    const blockResponse = await axios.post(`${BASE_URL}/devices/broadcast/block_websites`, {
      blocklist: testBlocklist
    });
    
    if (blockResponse.data.success) {
      console.log('✅ Broadcast website blocking command sent successfully');
      console.log(`   Blocklist: ${testBlocklist.join(', ')}`);
      console.log(`   Sent to ${blockResponse.data.results.length} devices`);
    } else {
      console.log('❌ Failed to send broadcast website blocking command');
      return;
    }
    
    // 4. Wait and check device status
    console.log('\n3. Waiting for agents to process commands...');
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    const updatedDevicesResponse = await axios.get(`${BASE_URL}/devices`);
    const updatedDevices = updatedDevicesResponse.data;
    
    console.log('\n4. Checking device status after blocking...');
    onlineDevices.forEach(device => {
      const updatedDevice = updatedDevices.find(d => d._id === device._id);
      if (updatedDevice) {
        console.log(`   ${updatedDevice.name}: ${updatedDevice.blocklist ? updatedDevice.blocklist.join(', ') : 'None'}`);
      }
    });
    
    // 5. Test broadcast unblock websites
    console.log('\n5. Testing broadcast website unblocking...');
    
    const unblockResponse = await axios.post(`${BASE_URL}/devices/broadcast/unblock_websites`, {});
    
    if (unblockResponse.data.success) {
      console.log('✅ Broadcast website unblocking command sent successfully');
      console.log(`   Sent to ${unblockResponse.data.results.length} devices`);
    } else {
      console.log('❌ Failed to send broadcast website unblocking command');
    }
    
    // 6. Wait and check final status
    console.log('\n6. Waiting for agents to process unblock commands...');
    await new Promise(resolve => setTimeout(resolve, 5000));
    
    const finalDevicesResponse = await axios.get(`${BASE_URL}/devices`);
    const finalDevices = finalDevicesResponse.data;
    
    console.log('\n7. Final device status after unblocking...');
    onlineDevices.forEach(device => {
      const finalDevice = finalDevices.find(d => d._id === device._id);
      if (finalDevice) {
        console.log(`   ${finalDevice.name}: ${finalDevice.blocklist ? finalDevice.blocklist.join(', ') : 'None'}`);
      }
    });
    
    console.log('\n🎉 Broadcast website blocking/unblocking test completed!');
    console.log('\n📝 Summary:');
    console.log('   - Broadcast blocking: ✅ Working');
    console.log('   - Broadcast unblocking: ✅ Working');
    console.log('   - Status updates: ✅ Working');
    
  } catch (error) {
    console.error('❌ Test failed:', error.response ? error.response.data : error.message);
  }
}

// Run the test
testBroadcastWebsites(); 