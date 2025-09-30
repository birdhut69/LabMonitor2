#!/usr/bin/env python3
"""
LabMonitor Feature Test Script
Tests all major features of the LabMonitor system
"""

import requests
import json
import time
import sys
from datetime import datetime

# Configuration
BACKEND_URL = "http://127.0.0.1:4000"
FRONTEND_URL = "http://127.0.0.1:5173"

# Test credentials
TEST_CREDENTIALS = {
    "admin": {"username": "admin", "password": "admin123"},
    "assistant": {"username": "assistant", "password": "assistant123"}
}

class LabMonitorTester:
    def __init__(self):
        self.token = None
        self.headers = {}
        self.test_results = []
        
    def log_test(self, test_name, success, message=""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        
    def authenticate(self):
        """Test authentication"""
        print("\n🔐 Testing Authentication...")
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/api/auth/login",
                json=TEST_CREDENTIALS["admin"],
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data["token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
                self.log_test("Authentication", True, f"Logged in as {data['user']['username']}")
                return True
            else:
                self.log_test("Authentication", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Authentication", False, f"Error: {str(e)}")
            return False
    
    def test_backend_health(self):
        """Test backend health endpoint"""
        print("\n🏥 Testing Backend Health...")
        
        try:
            response = requests.get(f"{BACKEND_URL}/api/health")
            
            if response.status_code == 200:
                data = response.json()
                self.log_test("Backend Health", True, f"Status: {data['status']}, Uptime: {data['uptime']}s")
                return True
            else:
                self.log_test("Backend Health", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Backend Health", False, f"Error: {str(e)}")
            return False
    
    def test_devices_endpoint(self):
        """Test devices endpoint"""
        print("\n💻 Testing Devices Endpoint...")
        
        try:
            response = requests.get(f"{BACKEND_URL}/api/devices", headers=self.headers)
            
            if response.status_code == 200:
                devices = response.json()
                online_count = sum(1 for device in devices if device.get("isOnline", False))
                self.log_test("Devices Endpoint", True, f"Found {len(devices)} devices, {online_count} online")
                return True
            else:
                self.log_test("Devices Endpoint", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Devices Endpoint", False, f"Error: {str(e)}")
            return False
    
    def test_settings_endpoint(self):
        """Test settings endpoint"""
        print("\n⚙️ Testing Settings Endpoint...")
        
        try:
            response = requests.get(f"{BACKEND_URL}/api/settings", headers=self.headers)
            
            if response.status_code == 200:
                settings = response.json()
                self.log_test("Settings Endpoint", True, f"Version: {settings.get('version', 'N/A')}")
                return True
            else:
                self.log_test("Settings Endpoint", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Settings Endpoint", False, f"Error: {str(e)}")
            return False
    
    def test_logs_endpoint(self):
        """Test logs endpoint"""
        print("\n📋 Testing Logs Endpoint...")
        
        try:
            response = requests.get(f"{BACKEND_URL}/api/logs", headers=self.headers)
            
            if response.status_code == 200:
                logs = response.json()
                self.log_test("Logs Endpoint", True, f"Found {len(logs)} log entries")
                return True
            else:
                self.log_test("Logs Endpoint", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Logs Endpoint", False, f"Error: {str(e)}")
            return False
    
    def test_exam_mode(self):
        """Test exam mode functionality"""
        print("\n📝 Testing Exam Mode...")
        
        try:
            # Check current exam mode status
            response = requests.get(f"{BACKEND_URL}/api/exam/status", headers=self.headers)
            
            if response.status_code == 200:
                status = response.json()
                current_status = status["status"]["examModeEnabled"]
                
                # Toggle exam mode
                new_status = not current_status
                toggle_response = requests.post(
                    f"{BACKEND_URL}/api/exam/toggle",
                    json={
                        "enabled": new_status,
                        "examName": "Feature Test Exam",
                        "examDuration": 60
                    },
                    headers=self.headers
                )
                
                if toggle_response.status_code == 200:
                    result = toggle_response.json()
                    self.log_test("Exam Mode Toggle", True, f"Enabled: {new_status}, Devices: {result.get('results', [])}")
                    return True
                else:
                    self.log_test("Exam Mode Toggle", False, f"Status: {toggle_response.status_code}")
                    return False
            else:
                self.log_test("Exam Mode Status", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Exam Mode", False, f"Error: {str(e)}")
            return False
    
    def test_device_commands(self):
        """Test device command functionality"""
        print("\n⚡ Testing Device Commands...")
        
        try:
            # Get first online device
            response = requests.get(f"{BACKEND_URL}/api/devices", headers=self.headers)
            
            if response.status_code == 200:
                devices = response.json()
                online_devices = [d for d in devices if d.get("isOnline", False)]
                
                if online_devices:
                    device = online_devices[0]
                    device_id = device["_id"]
                    
                    # Send ping command
                    cmd_response = requests.post(
                        f"{BACKEND_URL}/api/devices/{device_id}/command",
                        json={"command": "ping", "parameters": {}},
                        headers=self.headers
                    )
                    
                    if cmd_response.status_code == 200:
                        result = cmd_response.json()
                        self.log_test("Device Commands", True, f"Ping sent to {device['name']}")
                        return True
                    else:
                        self.log_test("Device Commands", False, f"Status: {cmd_response.status_code}")
                        return False
                else:
                    self.log_test("Device Commands", False, "No online devices found")
                    return False
            else:
                self.log_test("Device Commands", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Device Commands", False, f"Error: {str(e)}")
            return False
    
    def test_screen_viewing(self):
        """Test screen viewing functionality"""
        print("\n🖥️ Testing Screen Viewing...")
        
        try:
            # Get first online device
            response = requests.get(f"{BACKEND_URL}/api/devices", headers=self.headers)
            
            if response.status_code == 200:
                devices = response.json()
                online_devices = [d for d in devices if d.get("isOnline", False)]
                
                if online_devices:
                    device = online_devices[0]
                    device_id = device["_id"]
                    
                    # Start screen viewing
                    start_response = requests.post(
                        f"{BACKEND_URL}/api/screen-viewing/start/{device_id}",
                        json={"interval": 2000},
                        headers=self.headers
                    )
                    
                    if start_response.status_code == 200:
                        result = start_response.json()
                        self.log_test("Screen Viewing Start", True, f"Started for {device['name']}")
                        
                        # Stop screen viewing
                        time.sleep(2)
                        stop_response = requests.post(
                            f"{BACKEND_URL}/api/screen-viewing/stop/{device_id}",
                            headers=self.headers
                        )
                        
                        if stop_response.status_code == 200:
                            self.log_test("Screen Viewing Stop", True, f"Stopped for {device['name']}")
                            return True
                        else:
                            self.log_test("Screen Viewing Stop", False, f"Status: {stop_response.status_code}")
                            return False
                    else:
                        self.log_test("Screen Viewing Start", False, f"Status: {start_response.status_code}")
                        return False
                else:
                    self.log_test("Screen Viewing", False, "No online devices found")
                    return False
            else:
                self.log_test("Screen Viewing", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Screen Viewing", False, f"Error: {str(e)}")
            return False
    
    def test_frontend_accessibility(self):
        """Test frontend accessibility"""
        print("\n🌐 Testing Frontend Accessibility...")
        
        try:
            response = requests.get(FRONTEND_URL, timeout=10)
            
            if response.status_code == 200:
                self.log_test("Frontend Accessibility", True, "Frontend is accessible")
                return True
            else:
                self.log_test("Frontend Accessibility", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Frontend Accessibility", False, f"Error: {str(e)}")
            return False
    
    def test_websocket_server(self):
        """Test WebSocket server"""
        print("\n🔌 Testing WebSocket Server...")
        
        try:
            # Try to connect to WebSocket server
            import websocket
            
            ws_url = f"ws://localhost:4000/ws"
            ws = websocket.create_connection(ws_url, timeout=5)
            
            if ws.connected:
                ws.close()
                self.log_test("WebSocket Server", True, "WebSocket server is accessible")
                return True
            else:
                self.log_test("WebSocket Server", False, "WebSocket connection failed")
                return False
                
        except Exception as e:
            self.log_test("WebSocket Server", False, f"Error: {str(e)}")
            return False
    
    def test_bulk_operations(self):
        """Test bulk operations"""
        print("\n🔄 Testing Bulk Operations...")
        
        try:
            # Test bulk process kill
            response = requests.post(
                f"{BACKEND_URL}/api/devices/bulk/kill-process",
                json={"process_name": "test-process"},
                headers=self.headers
            )
            
            if response.status_code == 200:
                self.log_test("Bulk Operations", True, "Bulk operations endpoint accessible")
                return True
            else:
                self.log_test("Bulk Operations", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Bulk Operations", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting LabMonitor Feature Tests...")
        print("=" * 60)
        
        # Test backend health first
        if not self.test_backend_health():
            print("❌ Backend is not accessible. Please start the backend server.")
            return False
        
        # Test authentication
        if not self.authenticate():
            print("❌ Authentication failed. Please check credentials.")
            return False
        
        # Run all other tests
        self.test_devices_endpoint()
        self.test_settings_endpoint()
        self.test_logs_endpoint()
        self.test_exam_mode()
        self.test_device_commands()
        self.test_screen_viewing()
        self.test_frontend_accessibility()
        self.test_websocket_server()
        self.test_bulk_operations()
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 Test Summary")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [result for result in self.test_results if not result["success"]]
        if failed_tests:
            print("\n❌ Failed Tests:")
            for test in failed_tests:
                print(f"  - {test['test']}: {test['message']}")
        
        # Save results to file
        with open("test_results.json", "w") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total": total,
                    "passed": passed,
                    "failed": total - passed,
                    "success_rate": (passed/total)*100
                },
                "results": self.test_results
            }, f, indent=2)
        
        print(f"\n📄 Test results saved to test_results.json")
        
        return passed == total

def main():
    """Main function"""
    tester = LabMonitorTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! LabMonitor is working correctly.")
        sys.exit(0)
    else:
        print("\n⚠️ Some tests failed. Please check the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 