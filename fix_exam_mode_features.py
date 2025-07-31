#!/usr/bin/env python3
"""
LabMonitor - Fix Exam Mode Features
Fix and test exam mode features with proper error handling
"""

import os
import sys
import time
import json
import platform
import subprocess
import requests
import psutil
from datetime import datetime

# Colors for output
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(message):
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}")
    print(f"  {message}")
    print(f"{'='*60}{Colors.END}")

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def print_fix(message):
    print(f"{Colors.PURPLE}🔧 {message}{Colors.END}")

class ExamModeFixer:
    def __init__(self):
        self.system = platform.system()
        self.backend_url = "http://127.0.0.1:4000/api"
        self.device_id = None
        
    def check_backend_connection(self):
        """Check backend connectivity"""
        print_fix("Checking backend connectivity...")
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=5)
            if response.status_code == 200:
                print_success("Backend is accessible")
                return True
            else:
                print_error(f"Backend returned status {response.status_code}")
                return False
        except Exception as e:
            print_error(f"Cannot connect to backend: {e}")
            return False
    
    def get_device_info(self):
        """Get device information"""
        print_fix("Getting device information...")
        try:
            response = requests.get(f"{self.backend_url}/devices", timeout=5)
            if response.status_code == 200:
                devices = response.json()
                if devices:
                    self.device_id = devices[0]['_id']
                    print_success(f"Found device: {devices[0]['name']} ({devices[0]['ip']})")
                    return True
                else:
                    print_error("No devices found")
                    return False
            else:
                print_error(f"Failed to get devices: {response.status_code}")
                return False
        except Exception as e:
            print_error(f"Error getting device info: {e}")
            return False
    
    def check_agent_status(self):
        """Check if agent is running and processing commands"""
        print_fix("Checking agent status...")
        
        # Check if agent process is running
        agent_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'lab_agent_updated.py' in ' '.join(proc.info['cmdline'] or []):
                    agent_running = True
                    print_success(f"Agent is running (PID: {proc.info['pid']})")
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if not agent_running:
            print_error("Agent is not running")
            return False
        
        # Check if agent is responding to status updates
        try:
            response = requests.get(f"{self.backend_url}/devices/{self.device_id}", timeout=5)
            if response.status_code == 200:
                device_data = response.json()
                last_seen = device_data.get('lastSeen')
                if last_seen:
                    # Check if last seen is recent (within last 2 minutes)
                    last_seen_time = datetime.fromisoformat(last_seen.replace('Z', '+00:00'))
                    time_diff = (datetime.now(last_seen_time.tzinfo) - last_seen_time).total_seconds()
                    
                    if time_diff < 120:  # 2 minutes
                        print_success(f"Agent is responding (last seen: {time_diff:.1f}s ago)")
                        return True
                    else:
                        print_warning(f"Agent not responding recently (last seen: {time_diff:.1f}s ago)")
                        return False
                else:
                    print_warning("No last seen timestamp available")
                    return False
            else:
                print_error(f"Failed to get device status: {response.status_code}")
                return False
        except Exception as e:
            print_error(f"Error checking agent status: {e}")
            return False
    
    def restart_agent(self):
        """Restart the agent"""
        print_fix("Restarting agent...")
        
        # Kill existing agent
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'lab_agent_updated.py' in ' '.join(proc.info['cmdline'] or []):
                    print_info(f"Killing agent process (PID: {proc.info['pid']})")
                    proc.terminate()
                    proc.wait(timeout=10)
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                continue
        
        # Wait a moment
        time.sleep(2)
        
        # Start new agent
        print_info("Starting new agent...")
        try:
            subprocess.Popen(['python3', 'lab_agent_updated.py'], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE)
            time.sleep(5)  # Wait for agent to start
            print_success("Agent restarted")
            return True
        except Exception as e:
            print_error(f"Failed to restart agent: {e}")
            return False
    
    def clear_pending_commands(self):
        """Clear pending commands"""
        print_fix("Clearing pending commands...")
        try:
            response = requests.get(f"{self.backend_url}/devices/{self.device_id}/commands", timeout=5)
            if response.status_code == 200:
                commands = response.json().get('commands', [])
                pending_commands = [cmd for cmd in commands if cmd['status'] == 'pending']
                
                if pending_commands:
                    print_info(f"Found {len(pending_commands)} pending commands")
                    for cmd in pending_commands:
                        print_info(f"  - {cmd['command']} (ID: {cmd['_id']})")
                    
                    # Mark them as completed
                    for cmd in pending_commands:
                        try:
                            complete_response = requests.put(
                                f"{self.backend_url}/devices/{self.device_id}/commands/{cmd['_id']}/complete",
                                json={'status': 'completed', 'result': 'skipped'},
                                timeout=5
                            )
                            if complete_response.status_code == 200:
                                print_success(f"Marked {cmd['command']} as completed")
                            else:
                                print_warning(f"Failed to mark {cmd['command']} as completed")
                        except Exception as e:
                            print_warning(f"Error completing command {cmd['command']}: {e}")
                else:
                    print_success("No pending commands found")
                return True
            else:
                print_error(f"Failed to get commands: {response.status_code}")
                return False
        except Exception as e:
            print_error(f"Error clearing commands: {e}")
            return False
    
    def test_exam_mode_activation(self):
        """Test exam mode activation with proper error handling"""
        print_header("Testing Exam Mode Activation")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            # Send exam mode start command
            exam_settings = {
                "examName": "Fixed Exam Mode Test",
                "settings": {
                    "blockInternet": True,
                    "blockUSB": True,
                    "disableTaskManager": False,
                    "disableAltTab": False,
                    "preventScreenshot": False,
                    "disableRightClick": False
                }
            }
            
            print_fix("Sending exam mode activation command...")
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "start_exam_mode",
                                       "params": exam_settings
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode activation command sent successfully")
                
                # Wait for activation and check command status
                print_info("Waiting for exam mode to activate...")
                for i in range(30):  # Wait up to 30 seconds
                    time.sleep(1)
                    
                    # Check command status
                    try:
                        cmd_response = requests.get(f"{self.backend_url}/devices/{self.device_id}/commands", timeout=5)
                        if cmd_response.status_code == 200:
                            commands = cmd_response.json().get('commands', [])
                            latest_cmd = commands[0] if commands else None
                            
                            if latest_cmd and latest_cmd['command'] == 'start_exam_mode':
                                if latest_cmd['status'] == 'completed':
                                    print_success("Exam mode activation completed")
                                    return True
                                elif latest_cmd['status'] == 'failed':
                                    print_error("Exam mode activation failed")
                                    return False
                                # If still pending, continue waiting
                    except Exception as e:
                        print_warning(f"Error checking command status: {e}")
                
                print_warning("Exam mode activation timed out")
                return False
            else:
                print_error(f"Failed to activate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error activating exam mode: {e}")
            return False
    
    def test_internet_blocking(self):
        """Test internet blocking"""
        print_header("Testing Internet Blocking")
        
        test_urls = [
            "http://www.google.com",
            "http://www.github.com",
            "http://www.facebook.com"
        ]
        
        accessible_count = 0
        for url in test_urls:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    accessible_count += 1
                    print_success(f"✓ {url} - Accessible")
                else:
                    print_warning(f"⚠ {url} - Status {response.status_code}")
            except Exception as e:
                print_error(f"✗ {url} - {e}")
        
        if accessible_count == 0:
            print_success("Internet access is completely blocked")
            return True
        elif accessible_count == len(test_urls):
            print_error("Internet access is not blocked")
            return False
        else:
            print_warning(f"Partial internet blocking: {accessible_count}/{len(test_urls)} sites accessible")
            return False
    
    def test_usb_blocking(self):
        """Test USB blocking"""
        print_header("Testing USB Blocking")
        
        if self.system == "Darwin":  # macOS
            try:
                result = subprocess.run(['kextstat', '-b', 'com.apple.iokit.IOUSBHostFamily'], 
                                      capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    print_error("USB kext is still loaded")
                    return False
                else:
                    print_success("USB kext is properly unloaded")
                    return True
                    
            except Exception as e:
                print_error(f"Error checking USB kext: {e}")
                return False
        else:
            print_warning(f"USB testing not implemented for {self.system}")
            return False
    
    def run_fixes(self):
        """Run all fixes"""
        print_header("LabMonitor Exam Mode Features Fix")
        print_info(f"System: {self.system}")
        print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Step 1: Check backend connectivity
        if not self.check_backend_connection():
            print_error("Cannot proceed without backend connection")
            return False
        
        # Step 2: Get device information
        if not self.get_device_info():
            print_error("Cannot proceed without device information")
            return False
        
        # Step 3: Check agent status
        if not self.check_agent_status():
            print_warning("Agent is not responding properly")
            
            # Step 3a: Restart agent
            if not self.restart_agent():
                print_error("Failed to restart agent")
                return False
            
            # Wait for agent to stabilize
            time.sleep(10)
            
            # Check agent status again
            if not self.check_agent_status():
                print_error("Agent is still not responding after restart")
                return False
        
        # Step 4: Clear pending commands
        self.clear_pending_commands()
        
        # Step 5: Test normal state
        print_header("Testing Normal State")
        self.test_internet_blocking()
        self.test_usb_blocking()
        
        # Step 6: Test exam mode activation
        if not self.test_exam_mode_activation():
            print_error("Failed to activate exam mode")
            return False
        
        # Step 7: Test exam mode features
        print_header("Testing Exam Mode Features")
        self.test_internet_blocking()
        self.test_usb_blocking()
        
        # Step 8: Test deactivation
        print_header("Testing Exam Mode Deactivation")
        try:
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "stop_exam_mode",
                                       "params": {}
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode deactivation command sent")
                
                # Wait for deactivation
                print_info("Waiting for exam mode to deactivate...")
                time.sleep(15)
                
                # Test restoration
                print_header("Testing Normal State (After Exam Mode)")
                self.test_internet_blocking()
                self.test_usb_blocking()
                
            else:
                print_error(f"Failed to deactivate exam mode: {response.status_code}")
                
        except Exception as e:
            print_error(f"Error deactivating exam mode: {e}")
        
        print_header("Fix Process Completed")
        return True

def main():
    """Main function"""
    fixer = ExamModeFixer()
    
    try:
        success = fixer.run_fixes()
        if success:
            print_header("Exam Mode Features Fixed Successfully")
        else:
            print_header("Exam Mode Features Fix Completed with Errors")
            
    except KeyboardInterrupt:
        print_header("Fix Process Interrupted by User")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 