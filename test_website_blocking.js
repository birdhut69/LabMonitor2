const axios = require('axios');

const BASE_URL = 'http://127.0.0.1:4000/api';

async function testWebsiteBlocking() {
  console.log('🧪 Testing Website Blocking Feature...\n');

  try {
    // 1. Get all devices
    console.log('1. Fetching devices...');
    const devicesResponse = await axios.get(`${BASE_URL}/devices`);
    const devices = devicesResponse.data;
    
    if (devices.length === 0) {
      console.log('❌ No devices found. Please make sure at least one agent is running.');
      return;
    }
    
    console.log(`✅ Found ${devices.length} device(s)`);
    
    // 2. Find an online device
    const onlineDevice = devices.find(d => d.isOnline);
    if (!onlineDevice) {
      console.log('❌ No online devices found. Please make sure an agent is running and connected.');
      return;
    }
    
    console.log(`✅ Using online device: ${onlineDevice.name} (${onlineDevice.ip})`);
    
    // 3. Test individual device website blocking
    console.log('\n2. Testing individual device website blocking...');
    const testBlocklist = ['facebook.com', 'youtube.com', 'twitter.com'];
    
    const blockResponse = await axios.post(`${BASE_URL}/devices/${onlineDevice._id}/block_websites`, {
      blocklist: testBlocklist
    });
    
    if (blockResponse.data.success) {
      console.log('✅ Website blocking command sent successfully');
      console.log(`   Blocklist: ${testBlocklist.join(', ')}`);
    } else {
      console.log('❌ Failed to send website blocking command');
      return;
    }
    
    // 4. Test broadcast website blocking
    console.log('\n3. Testing broadcast website blocking...');
    const broadcastBlocklist = ['instagram.com', 'tiktok.com'];
    
    const broadcastResponse = await axios.post(`${BASE_URL}/devices/broadcast/block_websites`, {
      blocklist: broadcastBlocklist
    });
    
    if (broadcastResponse.data.success) {
      console.log('✅ Broadcast website blocking command sent successfully');
      console.log(`   Blocklist: ${broadcastBlocklist.join(', ')}`);
      console.log(`   Sent to ${broadcastResponse.data.results.length} devices`);
    } else {
      console.log('❌ Failed to send broadcast website blocking command');
    }
    
    // 5. Wait a moment and check device status
    console.log('\n4. Waiting for agent to process commands...');
    await new Promise(resolve => setTimeout(resolve, 3000));
    
    const updatedDevicesResponse = await axios.get(`${BASE_URL}/devices`);
    const updatedDevices = updatedDevicesResponse.data;
    const updatedDevice = updatedDevices.find(d => d._id === onlineDevice._id);
    
    if (updatedDevice) {
      console.log(`✅ Device status updated`);
      console.log(`   Blocklist: ${updatedDevice.blocklist ? updatedDevice.blocklist.join(', ') : 'None'}`);
      console.log(`   Process list: ${updatedDevice.procList ? updatedDevice.procList.join(', ') : 'None'}`);
    }
    
    console.log('\n🎉 Website blocking test completed successfully!');
    console.log('\n📝 To verify blocking is working:');
    console.log('   1. Check the agent console for blocking messages');
    console.log('   2. Try accessing blocked websites on the target device');
    console.log('   3. Check the hosts file on the target device');
    
  } catch (error) {
    console.error('❌ Test failed:', error.response ? error.response.data : error.message);
    
    if (error.code === 'ECONNREFUSED') {
      console.log('\n💡 Make sure the backend server is running:');
      console.log('   cd backend && node index.js');
    }
  }
}

// Run the test
testWebsiteBlocking(); 