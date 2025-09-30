#!/usr/bin/env python3
"""
LabMonitor Functional Testing Suite
Comprehensive functional tests for screen viewing, exam mode, device management, and user workflows
"""

import asyncio
import websockets
import requests
import json
import time
import threading
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import base64
import io
from PIL import Image
import concurrent.futures

logger = logging.getLogger(__name__)

class FunctionalTestConfig:
    """Configuration for functional tests"""
    def __init__(self):
        self.backend_url = "http://localhost:4000"
        self.websocket_url = "ws://localhost:4000/ws"
        self.admin_credentials = {"username": "admin", "password": "admin123"}
        self.test_user_credentials = {"username": "test_user", "password": "test_pass123"}
        self.timeout = 30
        self.screenshot_timeout = 10
        self.exam_timeout = 60
        self.device_response_timeout = 15

class ScreenViewingTester:
    """Test screen viewing functionality"""
    
    def __init__(self, config: FunctionalTestConfig):
        self.config = config
        self.session = requests.Session()
        self.admin_token = None
        self.test_results = []
        self.test_device_id = None
        
    def authenticate(self):
        """Authenticate as admin"""
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data["token"]
                self.session.headers.update({"Authorization": f"Bearer {self.admin_token}"})
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def create_test_device(self):
        """Create a test device for testing"""
        try:
            device_data = {
                "name": "Test Device - Screen Viewing",
                "platform": "Test Platform",
                "localIP": "192.168.1.100",
                "systemInfo": {
                    "hostname": "test-device",
                    "platform": "Linux",
                    "version": "Ubuntu 20.04"
                },
                "status": "On"
            }
            
            response = self.session.post(
                f"{self.config.backend_url}/api/devices/register",
                json=device_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                self.test_device_id = result.get("deviceId")
                logger.info(f"Test device created: {self.test_device_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to create test device: {e}")
            return False
    
    def test_start_screen_viewing(self):
        """Test starting screen viewing session"""
        if not self.test_device_id:
            return {"test": "start_screen_viewing", "passed": False, "error": "No test device"}
        
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/screen-viewing/start/{self.test_device_id}",
                json={"interval": 2000},
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "start_screen_viewing",
                    "passed": True,
                    "response": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "start_screen_viewing",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "start_screen_viewing",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_stop_screen_viewing(self):
        """Test stopping screen viewing session"""
        if not self.test_device_id:
            return {"test": "stop_screen_viewing", "passed": False, "error": "No test device"}
        
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/screen-viewing/stop/{self.test_device_id}",
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "stop_screen_viewing",
                    "passed": True,
                    "response": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "stop_screen_viewing",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "stop_screen_viewing",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def test_websocket_screen_viewing(self):
        """Test WebSocket-based screen viewing"""
        if not self.test_device_id:
            return {"test": "websocket_screen_viewing", "passed": False, "error": "No test device"}
        
        try:
            # Connect to WebSocket
            uri = f"{self.config.websocket_url}?deviceId={self.test_device_id}&token=test_token"
            
            async with websockets.connect(uri) as websocket:
                # Send screenshot data
                test_screenshot = self._generate_test_screenshot()
                
                message = {
                    "type": "screenshot",
                    "deviceId": self.test_device_id,
                    "data": test_screenshot,
                    "timestamp": datetime.now().isoformat()
                }
                
                await websocket.send(json.dumps(message))
                
                # Wait for response or timeout
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    return {
                        "test": "websocket_screen_viewing",
                        "passed": True,
                        "response_received": True,
                        "timestamp": datetime.now().isoformat()
                    }
                except asyncio.TimeoutError:
                    return {
                        "test": "websocket_screen_viewing",
                        "passed": True,  # No response is also acceptable for screenshots
                        "response_received": False,
                        "timestamp": datetime.now().isoformat()
                    }
                    
        except Exception as e:
            return {
                "test": "websocket_screen_viewing",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_screen_viewing_permissions(self):
        """Test screen viewing permissions for different user roles"""
        # Create a regular user session
        user_session = requests.Session()
        
        try:
            # Try to authenticate as regular user (create if doesn't exist)
            login_response = user_session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.test_user_credentials,
                timeout=10
            )
            
            if login_response.status_code != 200:
                # Create test user
                self.session.post(
                    f"{self.config.backend_url}/api/users",
                    json={
                        "username": self.config.test_user_credentials["username"],
                        "password": self.config.test_user_credentials["password"],
                        "role": "user"
                    },
                    timeout=10
                )
                
                # Try login again
                login_response = user_session.post(
                    f"{self.config.backend_url}/api/auth/login",
                    json=self.config.test_user_credentials,
                    timeout=10
                )
            
            if login_response.status_code == 200:
                user_token = login_response.json().get("token")
                user_session.headers.update({"Authorization": f"Bearer {user_token}"})
                
                # Try to start screen viewing as regular user
                response = user_session.post(
                    f"{self.config.backend_url}/api/screen-viewing/start/{self.test_device_id}",
                    json={"interval": 2000},
                    timeout=10
                )
                
                # Regular users should not be able to start screen viewing
                unauthorized_access = response.status_code == 200
                
                return {
                    "test": "screen_viewing_permissions",
                    "passed": not unauthorized_access,
                    "unauthorized_access": unauthorized_access,
                    "status_code": response.status_code,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "screen_viewing_permissions",
                    "passed": False,
                    "error": "Could not authenticate test user",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                "test": "screen_viewing_permissions",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_multiple_concurrent_viewers(self):
        """Test multiple concurrent screen viewing sessions"""
        if not self.test_device_id:
            return {"test": "concurrent_viewers", "passed": False, "error": "No test device"}
        
        try:
            # Start multiple viewing sessions concurrently
            sessions = []
            results = []
            
            def start_viewing_session(session_id):
                session = requests.Session()
                session.headers.update({"Authorization": f"Bearer {self.admin_token}"})
                
                response = session.post(
                    f"{self.config.backend_url}/api/screen-viewing/start/{self.test_device_id}",
                    json={"interval": 3000},
                    timeout=10
                )
                
                return {
                    "session_id": session_id,
                    "status_code": response.status_code,
                    "success": response.status_code == 200
                }
            
            # Start 5 concurrent sessions
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(start_viewing_session, i) for i in range(5)]
                
                for future in concurrent.futures.as_completed(futures):
                    results.append(future.result())
            
            successful_sessions = len([r for r in results if r["success"]])
            
            return {
                "test": "concurrent_viewers",
                "passed": successful_sessions > 0,  # At least one should succeed
                "total_sessions": len(results),
                "successful_sessions": successful_sessions,
                "results": results,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "test": "concurrent_viewers",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _generate_test_screenshot(self):
        """Generate a test screenshot as base64 data"""
        try:
            # Create a simple test image
            img = Image.new('RGB', (800, 600), color='blue')
            
            # Save to bytes
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='JPEG', quality=70)
            img_bytes.seek(0)
            
            # Convert to base64
            return base64.b64encode(img_bytes.getvalue()).decode('utf-8')
        except Exception:
            # Fallback to simple base64 string
            return base64.b64encode(b"test_screenshot_data").decode('utf-8')
    
    def cleanup(self):
        """Clean up test resources"""
        if self.test_device_id:
            try:
                self.session.delete(
                    f"{self.config.backend_url}/api/devices/{self.test_device_id}",
                    timeout=10
                )
            except Exception as e:
                logger.warning(f"Failed to clean up test device: {e}")

class ExamModeTester:
    """Test exam mode functionality"""
    
    def __init__(self, config: FunctionalTestConfig):
        self.config = config
        self.session = requests.Session()
        self.admin_token = None
        self.test_results = []
        self.test_device_ids = []
        
    def authenticate(self):
        """Authenticate as admin"""
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data["token"]
                self.session.headers.update({"Authorization": f"Bearer {self.admin_token}"})
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def create_test_devices(self, count: int = 3):
        """Create multiple test devices for exam mode testing"""
        try:
            for i in range(count):
                device_data = {
                    "name": f"Exam Test Device {i+1}",
                    "platform": "Test Platform",
                    "localIP": f"192.168.1.{100+i}",
                    "systemInfo": {
                        "hostname": f"exam-test-device-{i+1}",
                        "platform": "Linux",
                        "version": "Ubuntu 20.04"
                    },
                    "status": "On"
                }
                
                response = self.session.post(
                    f"{self.config.backend_url}/api/devices/register",
                    json=device_data,
                    timeout=10
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    device_id = result.get("deviceId")
                    self.test_device_ids.append(device_id)
                    logger.info(f"Exam test device created: {device_id}")
            
            return len(self.test_device_ids) > 0
        except Exception as e:
            logger.error(f"Failed to create test devices: {e}")
            return False
    
    def test_exam_mode_start(self):
        """Test starting exam mode"""
        try:
            exam_config = {
                "enabled": True,
                "examName": "Functional Test Exam",
                "examDuration": 30,  # 30 minutes
                "restrictions": {
                    "blockProcesses": ["chrome.exe", "firefox.exe", "notepad.exe"],
                    "blockWebsites": ["facebook.com", "youtube.com", "gmail.com"],
                    "blockUSB": True,
                    "blockTaskManager": True
                },
                "devices": self.test_device_ids[:2] if self.test_device_ids else []
            }
            
            response = self.session.post(
                f"{self.config.backend_url}/api/exam/toggle",
                json=exam_config,
                timeout=self.config.exam_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "exam_mode_start",
                    "passed": True,
                    "response": result,
                    "devices_affected": len(result.get("results", [])),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "exam_mode_start",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "exam_mode_start",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_exam_mode_status(self):
        """Test getting exam mode status"""
        try:
            response = self.session.get(
                f"{self.config.backend_url}/api/exam/status",
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "exam_mode_status",
                    "passed": True,
                    "status": result,
                    "exam_active": result.get("status", {}).get("examModeEnabled", False),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "exam_mode_status",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "exam_mode_status",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_process_blocking(self):
        """Test process blocking functionality"""
        if not self.test_device_ids:
            return {"test": "process_blocking", "passed": False, "error": "No test devices"}
        
        try:
            # Send process blocking command
            command_data = {
                "command": "block_processes",
                "parameters": {
                    "proc_list": ["notepad.exe", "calc.exe", "chrome.exe"]
                }
            }
            
            device_id = self.test_device_ids[0]
            response = self.session.post(
                f"{self.config.backend_url}/api/devices/{device_id}/command",
                json=command_data,
                timeout=self.config.device_response_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "process_blocking",
                    "passed": True,
                    "response": result,
                    "command_sent": True,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "process_blocking",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "process_blocking",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_website_blocking(self):
        """Test website blocking functionality"""
        if not self.test_device_ids:
            return {"test": "website_blocking", "passed": False, "error": "No test devices"}
        
        try:
            # Send website blocking command
            command_data = {
                "command": "block_websites",
                "parameters": {
                    "blocklist": ["facebook.com", "youtube.com", "twitter.com"]
                }
            }
            
            device_id = self.test_device_ids[0]
            response = self.session.post(
                f"{self.config.backend_url}/api/devices/{device_id}/command",
                json=command_data,
                timeout=self.config.device_response_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "website_blocking",
                    "passed": True,
                    "response": result,
                    "command_sent": True,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "website_blocking",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "website_blocking",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_bulk_device_commands(self):
        """Test bulk device command functionality"""
        if len(self.test_device_ids) < 2:
            return {"test": "bulk_device_commands", "passed": False, "error": "Need at least 2 test devices"}
        
        try:
            # Send bulk command to multiple devices
            bulk_command_data = {
                "command": "show_message",
                "parameters": {
                    "message": "This is a test message from functional testing",
                    "title": "Functional Test"
                },
                "devices": self.test_device_ids[:2]
            }
            
            response = self.session.post(
                f"{self.config.backend_url}/api/devices/bulk/command",
                json=bulk_command_data,
                timeout=self.config.device_response_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "bulk_device_commands",
                    "passed": True,
                    "response": result,
                    "devices_targeted": len(self.test_device_ids[:2]),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "bulk_device_commands",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "bulk_device_commands",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_exam_mode_stop(self):
        """Test stopping exam mode"""
        try:
            exam_config = {
                "enabled": False
            }
            
            response = self.session.post(
                f"{self.config.backend_url}/api/exam/toggle",
                json=exam_config,
                timeout=self.config.exam_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "exam_mode_stop",
                    "passed": True,
                    "response": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "exam_mode_stop",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "exam_mode_stop",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_exam_permissions(self):
        """Test exam mode permissions for different user roles"""
        # Create a regular user session
        user_session = requests.Session()
        
        try:
            # Try to authenticate as regular user
            login_response = user_session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.test_user_credentials,
                timeout=10
            )
            
            if login_response.status_code == 200:
                user_token = login_response.json().get("token")
                user_session.headers.update({"Authorization": f"Bearer {user_token}"})
                
                # Try to start exam mode as regular user
                response = user_session.post(
                    f"{self.config.backend_url}/api/exam/toggle",
                    json={"enabled": True, "examName": "Unauthorized Exam"},
                    timeout=10
                )
                
                # Regular users should not be able to control exam mode
                unauthorized_access = response.status_code == 200
                
                return {
                    "test": "exam_permissions",
                    "passed": not unauthorized_access,
                    "unauthorized_access": unauthorized_access,
                    "status_code": response.status_code,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "exam_permissions",
                    "passed": False,
                    "error": "Could not authenticate test user",
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                "test": "exam_permissions",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def cleanup(self):
        """Clean up test resources"""
        # Stop exam mode if active
        try:
            self.session.post(
                f"{self.config.backend_url}/api/exam/toggle",
                json={"enabled": False},
                timeout=10
            )
        except Exception:
            pass
        
        # Delete test devices
        for device_id in self.test_device_ids:
            try:
                self.session.delete(
                    f"{self.config.backend_url}/api/devices/{device_id}",
                    timeout=10
                )
            except Exception as e:
                logger.warning(f"Failed to clean up test device {device_id}: {e}")

class BroadcastTester:
    """Test broadcast functionality"""
    
    def __init__(self, config: FunctionalTestConfig):
        self.config = config
        self.session = requests.Session()
        self.admin_token = None
        self.test_results = []
        self.test_device_ids = []
        self.broadcast_id = None
        
    def authenticate(self):
        """Authenticate as admin"""
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data["token"]
                self.session.headers.update({"Authorization": f"Bearer {self.admin_token}"})
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def create_test_devices(self, count: int = 3):
        """Create test devices for broadcast testing"""
        try:
            for i in range(count):
                device_data = {
                    "name": f"Broadcast Test Device {i+1}",
                    "platform": "Test Platform",
                    "localIP": f"192.168.1.{200+i}",
                    "systemInfo": {
                        "hostname": f"broadcast-test-device-{i+1}",
                        "platform": "Linux",
                        "version": "Ubuntu 20.04"
                    },
                    "status": "On"
                }
                
                response = self.session.post(
                    f"{self.config.backend_url}/api/devices/register",
                    json=device_data,
                    timeout=10
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    device_id = result.get("deviceId")
                    self.test_device_ids.append(device_id)
                    logger.info(f"Broadcast test device created: {device_id}")
            
            return len(self.test_device_ids) > 0
        except Exception as e:
            logger.error(f"Failed to create test devices: {e}")
            return False
    
    def test_start_broadcast(self):
        """Test starting broadcast session"""
        try:
            broadcast_config = {
                "quality": 70,
                "interval": 2000,
                "devices": self.test_device_ids
            }
            
            response = self.session.post(
                f"{self.config.backend_url}/api/screen-viewing/broadcast/start",
                json=broadcast_config,
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                self.broadcast_id = result.get("broadcastId")
                return {
                    "test": "start_broadcast",
                    "passed": True,
                    "response": result,
                    "broadcast_id": self.broadcast_id,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "start_broadcast",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "start_broadcast",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_broadcast_status(self):
        """Test getting broadcast status"""
        if not self.broadcast_id:
            return {"test": "broadcast_status", "passed": False, "error": "No active broadcast"}
        
        try:
            response = self.session.get(
                f"{self.config.backend_url}/api/screen-viewing/broadcast/{self.broadcast_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "broadcast_status",
                    "passed": True,
                    "status": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "broadcast_status",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "broadcast_status",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_stop_broadcast(self):
        """Test stopping broadcast session"""
        if not self.broadcast_id:
            return {"test": "stop_broadcast", "passed": False, "error": "No active broadcast"}
        
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/screen-viewing/broadcast/stop",
                json={"broadcastId": self.broadcast_id},
                timeout=self.config.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "test": "stop_broadcast",
                    "passed": True,
                    "response": result,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "test": "stop_broadcast",
                    "passed": False,
                    "status_code": response.status_code,
                    "response": response.text,
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "test": "stop_broadcast",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def cleanup(self):
        """Clean up test resources"""
        # Stop broadcast if active
        if self.broadcast_id:
            try:
                self.session.post(
                    f"{self.config.backend_url}/api/screen-viewing/broadcast/stop",
                    json={"broadcastId": self.broadcast_id},
                    timeout=10
                )
            except Exception:
                pass
        
        # Delete test devices
        for device_id in self.test_device_ids:
            try:
                self.session.delete(
                    f"{self.config.backend_url}/api/devices/{device_id}",
                    timeout=10
                )
            except Exception as e:
                logger.warning(f"Failed to clean up test device {device_id}: {e}")

class FunctionalTestSuite:
    """Main functional test suite"""
    
    def __init__(self, backend_url: str = "http://localhost:4000"):
        self.config = FunctionalTestConfig()
        self.config.backend_url = backend_url
        self.config.websocket_url = backend_url.replace('http', 'ws') + '/ws'
        self.test_results = []
        
    async def run_comprehensive_tests(self):
        """Run comprehensive functional test suite"""
        logger.info("Starting comprehensive functional test suite...")
        
        # Initialize testers
        screen_tester = ScreenViewingTester(self.config)
        exam_tester = ExamModeTester(self.config)
        broadcast_tester = BroadcastTester(self.config)
        
        all_results = []
        
        try:
            # Screen Viewing Tests
            logger.info("Running screen viewing tests...")
            if screen_tester.authenticate() and screen_tester.create_test_device():
                
                # Run screen viewing tests
                all_results.append(screen_tester.test_start_screen_viewing())
                all_results.append(await screen_tester.test_websocket_screen_viewing())
                all_results.append(screen_tester.test_screen_viewing_permissions())
                all_results.append(screen_tester.test_multiple_concurrent_viewers())
                all_results.append(screen_tester.test_stop_screen_viewing())
                
                screen_tester.cleanup()
            else:
                all_results.append({
                    "test": "screen_viewing_setup",
                    "passed": False,
                    "error": "Failed to set up screen viewing tests",
                    "timestamp": datetime.now().isoformat()
                })
            
            # Exam Mode Tests
            logger.info("Running exam mode tests...")
            if exam_tester.authenticate() and exam_tester.create_test_devices():
                
                # Run exam mode tests
                all_results.append(exam_tester.test_exam_mode_start())
                all_results.append(exam_tester.test_exam_mode_status())
                all_results.append(exam_tester.test_process_blocking())
                all_results.append(exam_tester.test_website_blocking())
                all_results.append(exam_tester.test_bulk_device_commands())
                all_results.append(exam_tester.test_exam_permissions())
                all_results.append(exam_tester.test_exam_mode_stop())
                
                exam_tester.cleanup()
            else:
                all_results.append({
                    "test": "exam_mode_setup",
                    "passed": False,
                    "error": "Failed to set up exam mode tests",
                    "timestamp": datetime.now().isoformat()
                })
            
            # Broadcast Tests
            logger.info("Running broadcast tests...")
            if broadcast_tester.authenticate() and broadcast_tester.create_test_devices():
                
                # Run broadcast tests
                all_results.append(broadcast_tester.test_start_broadcast())
                all_results.append(broadcast_tester.test_broadcast_status())
                all_results.append(broadcast_tester.test_stop_broadcast())
                
                broadcast_tester.cleanup()
            else:
                all_results.append({
                    "test": "broadcast_setup",
                    "passed": False,
                    "error": "Failed to set up broadcast tests",
                    "timestamp": datetime.now().isoformat()
                })
            
        except Exception as e:
            logger.error(f"Error in functional tests: {e}")
            all_results.append({
                "test": "functional_test_suite",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
        
        self.test_results = all_results
        return all_results
    
    def generate_functional_report(self):
        """Generate functional test report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"functional_test_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Functional Test Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Backend URL:** {self.config.backend_url}\n\n")
            
            # Executive Summary
            total_tests = len(self.test_results)
            passed_tests = len([r for r in self.test_results if r.get('passed')])
            failed_tests = total_tests - passed_tests
            
            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Tests:** {total_tests}\n")
            f.write(f"- **Passed:** {passed_tests}\n")
            f.write(f"- **Failed:** {failed_tests}\n")
            f.write(f"- **Success Rate:** {(passed_tests/total_tests)*100:.1f}%\n\n")
            
            # Test Categories
            categories = {
                'Screen Viewing': ['screen_viewing', 'websocket_screen_viewing', 'concurrent_viewers'],
                'Exam Mode': ['exam_mode', 'process_blocking', 'website_blocking', 'bulk_device'],
                'Broadcast': ['broadcast', 'start_broadcast', 'stop_broadcast'],
                'Permissions': ['permissions', 'unauthorized']
            }
            
            f.write("## Test Results by Category\n\n")
            
            for category, keywords in categories.items():
                category_tests = [r for r in self.test_results 
                                if any(keyword in r.get('test', '') for keyword in keywords)]
                
                if category_tests:
                    category_passed = len([r for r in category_tests if r.get('passed')])
                    category_total = len(category_tests)
                    
                    f.write(f"### {category}\n")
                    f.write(f"- **Tests:** {category_total}\n")
                    f.write(f"- **Passed:** {category_passed}\n")
                    f.write(f"- **Success Rate:** {(category_passed/category_total)*100:.1f}%\n\n")
            
            # Detailed Results
            f.write("## Detailed Test Results\n\n")
            f.write("| Test | Status | Details |\n")
            f.write("|------|--------|----------|\n")
            
            for result in self.test_results:
                test_name = result.get('test', 'Unknown')
                passed = result.get('passed', False)
                status = "✅ PASS" if passed else "❌ FAIL"
                
                details = ""
                if 'error' in result:
                    details = f"Error: {result['error'][:50]}..."
                elif 'devices_affected' in result:
                    details = f"Devices: {result['devices_affected']}"
                elif 'response_received' in result:
                    details = f"Response: {result['response_received']}"
                
                f.write(f"| {test_name.replace('_', ' ').title()} | {status} | {details} |\n")
            
            f.write("\n## Functional Issues Found\n\n")
            
            failed_tests_list = [r for r in self.test_results if not r.get('passed')]
            if failed_tests_list:
                for test in failed_tests_list:
                    f.write(f"- **{test['test'].replace('_', ' ').title()}:** ")
                    if 'error' in test:
                        f.write(f"{test['error']}\n")
                    else:
                        f.write(f"Test failed (Status: {test.get('status_code', 'Unknown')})\n")
            else:
                f.write("No functional issues detected.\n")
            
            f.write("\n## Recommendations\n\n")
            
            if failed_tests_list:
                f.write("### Immediate Actions\n")
                f.write("1. Review failed test cases and fix underlying issues\n")
                f.write("2. Verify device registration and authentication processes\n")
                f.write("3. Check WebSocket connectivity and message handling\n")
                f.write("4. Validate exam mode command execution\n\n")
            
            f.write("### General Improvements\n")
            f.write("1. **Error Handling:** Improve error messages and user feedback\n")
            f.write("2. **Performance:** Optimize response times for device commands\n")
            f.write("3. **Reliability:** Add retry mechanisms for failed operations\n")
            f.write("4. **Monitoring:** Implement better logging and monitoring\n")
            f.write("5. **User Experience:** Enhance UI feedback for long operations\n")
        
        logger.info(f"Functional test report generated: {report_file}")
        return report_file

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='LabMonitor Functional Test Suite')
    parser.add_argument('--backend-url', default='http://localhost:4000', help='Backend URL')
    parser.add_argument('--timeout', type=int, default=30, help='Test timeout in seconds')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('functional_test.log'),
            logging.StreamHandler()
        ]
    )
    
    # Initialize test suite
    test_suite = FunctionalTestSuite(args.backend_url)
    test_suite.config.timeout = args.timeout
    
    try:
        # Run comprehensive functional tests
        results = asyncio.run(test_suite.run_comprehensive_tests())
        
        # Generate report
        report_file = test_suite.generate_functional_report()
        
        # Print summary
        total_tests = len(results)
        passed_tests = len([r for r in results if r.get('passed')])
        
        print("\n" + "="*60)
        print("🧪 FUNCTIONAL TEST SUITE COMPLETED!")
        print("="*60)
        print(f"📊 Results: {passed_tests}/{total_tests} tests passed")
        print(f"📄 Report: {report_file}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        if success_rate >= 90:
            print("✅ All major functionality working correctly")
            return 0
        elif success_rate >= 75:
            print("⚠️  Some functionality issues detected")
            return 1
        else:
            print("❌ Significant functionality issues detected")
            return 2
        
    except Exception as e:
        logger.error(f"Functional test suite failed: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
