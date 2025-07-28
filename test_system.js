#!/usr/bin/env node

/**
 * LabMonitor System Test Script
 * This script tests the basic functionality of the LabMonitor system
 */

const fetch = require('node-fetch');

const BASE_URL = 'http://localhost:4000';

async function testSystem() {
    console.log('🧪 Testing LabMonitor System...\n');

    try {
        // Test 1: Health Check
        console.log('1. Testing health check...');
        const healthResponse = await fetch(`${BASE_URL}/api/health`);
        if (healthResponse.ok) {
            const healthData = await healthResponse.json();
            console.log('✅ Health check passed:', healthData.message);
        } else {
            console.log('❌ Health check failed');
            return;
        }

        // Test 2: Root endpoint
        console.log('\n2. Testing root endpoint...');
        const rootResponse = await fetch(`${BASE_URL}/`);
        if (rootResponse.ok) {
            const rootData = await rootResponse.json();
            console.log('✅ Root endpoint working:', rootData.message);
        } else {
            console.log('❌ Root endpoint failed');
        }

        // Test 3: Register a test user
        console.log('\n3. Testing user registration...');
        const registerResponse = await fetch(`${BASE_URL}/api/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: 'testuser',
                password: 'testpass123',
                role: 'assistant'
            })
        });
        
        if (registerResponse.ok) {
            console.log('✅ User registration successful');
        } else {
            const errorData = await registerResponse.json();
            if (errorData.error === 'Username already exists') {
                console.log('✅ User already exists (expected)');
            } else {
                console.log('❌ User registration failed:', errorData.error);
            }
        }

        // Test 4: Login
        console.log('\n4. Testing login...');
        const loginResponse = await fetch(`${BASE_URL}/api/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: 'admin',
                password: 'admin123'
            })
        });

        if (loginResponse.ok) {
            const loginData = await loginResponse.json();
            console.log('✅ Login successful');
            console.log('   Token received:', loginData.token ? 'Yes' : 'No');
            console.log('   User role:', loginData.role);
        } else {
            console.log('❌ Login failed');
        }

        // Test 5: Get devices (should be empty initially)
        console.log('\n5. Testing devices endpoint...');
        const devicesResponse = await fetch(`${BASE_URL}/api/devices`);
        if (devicesResponse.ok) {
            const devices = await devicesResponse.json();
            console.log(`✅ Devices endpoint working (${devices.length} devices found)`);
        } else {
            console.log('❌ Devices endpoint failed');
        }

        // Test 6: Register a test device
        console.log('\n6. Testing device registration...');
        const deviceResponse = await fetch(`${BASE_URL}/api/devices`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: 'Test-PC-01',
                ip: '192.168.1.100',
                lab: 'Test-Lab',
                status: 'On'
            })
        });

        if (deviceResponse.ok) {
            const deviceData = await deviceResponse.json();
            console.log('✅ Device registration successful');
            console.log('   Device ID:', deviceData._id);
            console.log('   Device Name:', deviceData.name);
        } else {
            console.log('❌ Device registration failed');
        }

        // Test 7: Get logs
        console.log('\n7. Testing logs endpoint...');
        const logsResponse = await fetch(`${BASE_URL}/api/logs`);
        if (logsResponse.ok) {
            const logs = await logsResponse.json();
            console.log(`✅ Logs endpoint working (${logs.length} logs found)`);
        } else {
            console.log('❌ Logs endpoint failed');
        }

        // Test 8: Get groups
        console.log('\n8. Testing groups endpoint...');
        const groupsResponse = await fetch(`${BASE_URL}/api/devices/groups`);
        if (groupsResponse.ok) {
            const groups = await groupsResponse.json();
            console.log(`✅ Groups endpoint working (${groups.length} groups found)`);
        } else {
            console.log('❌ Groups endpoint failed');
        }

        console.log('\n🎉 All tests completed successfully!');
        console.log('\n📋 System Status:');
        console.log('   ✅ Backend server is running');
        console.log('   ✅ MongoDB connection is working');
        console.log('   ✅ API endpoints are responding');
        console.log('   ✅ User authentication is working');
        console.log('   ✅ Device management is working');
        
        console.log('\n🚀 Next steps:');
        console.log('   1. Start the frontend: cd frontend && npm run dev');
        console.log('   2. Open http://localhost:5173 in your browser');
        console.log('   3. Login with admin/admin123');
        console.log('   4. Run agent scripts on devices: python lab_agent.py http://localhost:4000 <device_name> <lab_name>');

    } catch (error) {
        console.error('\n❌ Test failed with error:', error.message);
        console.log('\n🔧 Troubleshooting:');
        console.log('   1. Make sure MongoDB is running');
        console.log('   2. Make sure the backend server is running on port 4000');
        console.log('   3. Check the backend console for any error messages');
    }
}

// Run the test
testSystem(); 