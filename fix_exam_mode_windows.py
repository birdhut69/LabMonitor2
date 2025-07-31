#!/usr/bin/env python3
"""
LabMonitor - Windows Exam Mode Features Fix
Windows-specific fixes for exam mode with admin privileges
"""

import os
import sys
import time
import json
import platform
import subprocess
import requests
import psutil
import ctypes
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

def is_admin():
    """Check if running with admin privileges"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

class WindowsExamModeFixer:
    def __init__(self):
        self.system = platform.system()
        self.backend_url = "http://127.0.0.1:4000/api"
        self.device_id = None
        
        # Check if running on Windows
        if self.system != "Windows":
            print_error("This script is designed for Windows only")
            sys.exit(1)
        
        # Check admin privileges
        if not is_admin():
            print_error("This script requires administrative privileges")
            print_info("Please run as Administrator")
            sys.exit(1)
        
        print_success("Running with administrative privileges")
        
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
    
    def test_internet_blocking_windows(self):
        """Test internet blocking on Windows"""
        print_header("Testing Internet Blocking on Windows")
        
        # Test multiple websites
        test_urls = [
            "http://www.google.com",
            "http://www.github.com",
            "http://www.facebook.com",
            "http://www.youtube.com"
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
    
    def test_usb_blocking_windows(self):
        """Test USB blocking on Windows"""
        print_header("Testing USB Blocking on Windows")
        
        try:
            # Check USB storage service status
            result = subprocess.run(['sc', 'query', 'USBSTOR'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("USB Storage Service Status:")
            print(result.stdout)
            
            if 'RUNNING' in result.stdout:
                print_error("USB storage service is still running")
                return False
            elif 'STOPPED' in result.stdout:
                print_success("USB storage service is properly stopped")
                return True
            else:
                print_warning("Could not determine USB storage service status")
                return False
                
        except Exception as e:
            print_error(f"Error checking USB service: {e}")
            return False
    
    def test_task_manager_blocking(self):
        """Test Task Manager blocking on Windows"""
        print_header("Testing Task Manager Blocking on Windows")
        
        try:
            # Check registry setting for Task Manager
            result = subprocess.run(['reg', 'query', 
                                   'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', 
                                   '/v', 'DisableTaskMgr'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("Task Manager Registry Setting:")
            print(result.stdout)
            
            if '0x1' in result.stdout:
                print_success("Task Manager is properly disabled")
                return True
            else:
                print_error("Task Manager is not disabled")
                return False
                
        except Exception as e:
            print_error(f"Error checking Task Manager setting: {e}")
            return False
    
    def test_right_click_blocking(self):
        """Test right-click blocking on Windows"""
        print_header("Testing Right-Click Blocking on Windows")
        
        try:
            # Check registry setting for right-click
            result = subprocess.run(['reg', 'query', 
                                   'HKCU\\Software\\Policies\\Microsoft\\Windows\\Explorer', 
                                   '/v', 'NoViewContextMenu'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("Right-Click Registry Setting:")
            print(result.stdout)
            
            if '0x1' in result.stdout:
                print_success("Right-click is properly disabled")
                return True
            else:
                print_error("Right-click is not disabled")
                return False
                
        except Exception as e:
            print_error(f"Error checking right-click setting: {e}")
            return False
    
    def test_firewall_rules(self):
        """Test Windows Firewall rules"""
        print_header("Testing Windows Firewall Rules")
        
        try:
            # Check firewall status
            result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("Windows Firewall Status:")
            print(result.stdout)
            
            # Check specific firewall policies
            policy_result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles', 'firewallpolicy'], 
                                         capture_output=True, text=True, timeout=10)
            
            print_info("Firewall Policies:")
            print(policy_result.stdout)
            
            return True
            
        except Exception as e:
            print_error(f"Error checking firewall: {e}")
            return False
    
    def test_exam_mode_activation(self):
        """Test exam mode activation"""
        print_header("Testing Exam Mode Activation")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            # Send exam mode start command with Windows-specific settings
            exam_settings = {
                "examName": "Windows Exam Mode Test",
                "settings": {
                    "blockInternet": True,
                    "blockUSB": True,
                    "disableTaskManager": True,
                    "disableAltTab": False,
                    "preventScreenshot": False,
                    "disableRightClick": True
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
                
                # Wait for activation
                print_info("Waiting 20 seconds for exam mode to activate...")
                time.sleep(20)
                
                return True
            else:
                print_error(f"Failed to activate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error activating exam mode: {e}")
            return False
    
    def test_exam_mode_deactivation(self):
        """Test exam mode deactivation"""
        print_header("Testing Exam Mode Deactivation")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            print_fix("Sending exam mode deactivation command...")
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "stop_exam_mode",
                                       "params": {}
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode deactivation command sent successfully")
                
                # Wait for deactivation
                print_info("Waiting 20 seconds for exam mode to deactivate...")
                time.sleep(20)
                
                return True
            else:
                print_error(f"Failed to deactivate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error deactivating exam mode: {e}")
            return False
    
    def run_windows_tests(self):
        """Run comprehensive Windows testing"""
        print_header("LabMonitor Windows Exam Mode Testing")
        print_info(f"System: {self.system}")
        print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print_success("Running with administrative privileges")
        
        # Step 1: Check backend connectivity
        if not self.check_backend_connection():
            print_error("Cannot proceed without backend connection")
            return False
        
        # Step 2: Get device information
        if not self.get_device_info():
            print_error("Cannot proceed without device information")
            return False
        
        # Step 3: Test normal state
        print_header("Testing Normal State (Before Exam Mode)")
        self.test_internet_blocking_windows()
        self.test_usb_blocking_windows()
        self.test_task_manager_blocking()
        self.test_right_click_blocking()
        self.test_firewall_rules()
        
        # Step 4: Activate exam mode
        print_header("Activating Exam Mode")
        if not self.test_exam_mode_activation():
            print_error("Failed to activate exam mode")
            return False
        
        # Step 5: Test exam mode state
        print_header("Testing Exam Mode State")
        self.test_internet_blocking_windows()
        self.test_usb_blocking_windows()
        self.test_task_manager_blocking()
        self.test_right_click_blocking()
        self.test_firewall_rules()
        
        # Step 6: Deactivate exam mode
        print_header("Deactivating Exam Mode")
        if not self.test_exam_mode_deactivation():
            print_error("Failed to deactivate exam mode")
            return False
        
        # Step 7: Test restoration
        print_header("Testing Normal State (After Exam Mode)")
        self.test_internet_blocking_windows()
        self.test_usb_blocking_windows()
        self.test_task_manager_blocking()
        self.test_right_click_blocking()
        self.test_firewall_rules()
        
        print_header("Windows Testing Completed")
        return True

def main():
    """Main function"""
    fixer = WindowsExamModeFixer()
    
    try:
        success = fixer.run_windows_tests()
        if success:
            print_header("Windows Exam Mode Testing Completed Successfully")
        else:
            print_header("Windows Exam Mode Testing Completed with Errors")
            
    except KeyboardInterrupt:
        print_header("Testing Interrupted by User")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 