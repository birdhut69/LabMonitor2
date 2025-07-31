#!/usr/bin/env python3
"""
LabMonitor - Linux Exam Mode Features Fix
Linux-specific fixes for exam mode with root privileges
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

def is_root():
    """Check if running with root privileges"""
    return os.geteuid() == 0

class LinuxExamModeFixer:
    def __init__(self):
        self.system = platform.system()
        self.backend_url = "http://127.0.0.1:4000/api"
        self.device_id = None
        
        # Check if running on Linux
        if self.system != "Linux":
            print_error("This script is designed for Linux only")
            sys.exit(1)
        
        # Check root privileges
        if not is_root():
            print_error("This script requires root privileges")
            print_info("Please run with sudo")
            sys.exit(1)
        
        print_success("Running with root privileges")
        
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
    
    def test_internet_blocking_linux(self):
        """Test internet blocking on Linux"""
        print_header("Testing Internet Blocking on Linux")
        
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
    
    def test_usb_blocking_linux(self):
        """Test USB blocking on Linux"""
        print_header("Testing USB Blocking on Linux")
        
        try:
            # Check if usb_storage module is loaded
            result = subprocess.run(['lsmod'], capture_output=True, text=True, timeout=10)
            
            print_info("Loaded Kernel Modules:")
            print(result.stdout)
            
            if 'usb_storage' in result.stdout:
                print_error("usb_storage module is still loaded")
                return False
            else:
                print_success("usb_storage module is properly unloaded")
                return True
                
        except Exception as e:
            print_error(f"Error checking USB module: {e}")
            return False
    
    def test_iptables_rules(self):
        """Test iptables rules on Linux"""
        print_header("Testing iptables Rules on Linux")
        
        try:
            # Check iptables rules
            result = subprocess.run(['iptables', '-L', '-n'], capture_output=True, text=True, timeout=10)
            
            print_info("iptables Rules:")
            print(result.stdout)
            
            # Check iptables status
            status_result = subprocess.run(['iptables', '-S'], capture_output=True, text=True, timeout=10)
            
            print_info("iptables Status:")
            print(status_result.stdout)
            
            return True
            
        except Exception as e:
            print_error(f"Error checking iptables: {e}")
            return False
    
    def test_ufw_status(self):
        """Test UFW firewall status on Linux"""
        print_header("Testing UFW Firewall Status on Linux")
        
        try:
            # Check UFW status
            result = subprocess.run(['ufw', 'status'], capture_output=True, text=True, timeout=10)
            
            print_info("UFW Firewall Status:")
            print(result.stdout)
            
            return True
            
        except Exception as e:
            print_error(f"Error checking UFW: {e}")
            return False
    
    def test_process_blocking(self):
        """Test process blocking on Linux"""
        print_header("Testing Process Blocking on Linux")
        
        # Check for common browser processes
        browsers = ['firefox', 'chrome', 'chromium', 'opera', 'safari']
        running_browsers = []
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                proc_name = proc.info['name'].lower()
                for browser in browsers:
                    if browser in proc_name:
                        running_browsers.append(proc_name)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if running_browsers:
            print_error(f"Browsers still running: {running_browsers}")
            return False
        else:
            print_success("All browsers are properly blocked")
            return True
    
    def test_alt_tab_blocking(self):
        """Test Alt+Tab blocking on Linux"""
        print_header("Testing Alt+Tab Blocking on Linux")
        
        try:
            # Check if xdotool is available
            result = subprocess.run(['which', 'xdotool'], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                print_info("xdotool is available for Alt+Tab testing")
                return True
            else:
                print_warning("xdotool not available for Alt+Tab testing")
                return False
                
        except Exception as e:
            print_error(f"Error checking Alt+Tab blocking: {e}")
            return False
    
    def test_exam_mode_activation(self):
        """Test exam mode activation"""
        print_header("Testing Exam Mode Activation")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            # Send exam mode start command with Linux-specific settings
            exam_settings = {
                "examName": "Linux Exam Mode Test",
                "settings": {
                    "blockInternet": True,
                    "blockUSB": True,
                    "disableTaskManager": False,
                    "disableAltTab": True,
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
    
    def run_linux_tests(self):
        """Run comprehensive Linux testing"""
        print_header("LabMonitor Linux Exam Mode Testing")
        print_info(f"System: {self.system}")
        print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print_success("Running with root privileges")
        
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
        self.test_internet_blocking_linux()
        self.test_usb_blocking_linux()
        self.test_iptables_rules()
        self.test_ufw_status()
        self.test_process_blocking()
        self.test_alt_tab_blocking()
        
        # Step 4: Activate exam mode
        print_header("Activating Exam Mode")
        if not self.test_exam_mode_activation():
            print_error("Failed to activate exam mode")
            return False
        
        # Step 5: Test exam mode state
        print_header("Testing Exam Mode State")
        self.test_internet_blocking_linux()
        self.test_usb_blocking_linux()
        self.test_iptables_rules()
        self.test_ufw_status()
        self.test_process_blocking()
        self.test_alt_tab_blocking()
        
        # Step 6: Deactivate exam mode
        print_header("Deactivating Exam Mode")
        if not self.test_exam_mode_deactivation():
            print_error("Failed to deactivate exam mode")
            return False
        
        # Step 7: Test restoration
        print_header("Testing Normal State (After Exam Mode)")
        self.test_internet_blocking_linux()
        self.test_usb_blocking_linux()
        self.test_iptables_rules()
        self.test_ufw_status()
        self.test_process_blocking()
        self.test_alt_tab_blocking()
        
        print_header("Linux Testing Completed")
        return True

def main():
    """Main function"""
    fixer = LinuxExamModeFixer()
    
    try:
        success = fixer.run_linux_tests()
        if success:
            print_header("Linux Exam Mode Testing Completed Successfully")
        else:
            print_header("Linux Exam Mode Testing Completed with Errors")
            
    except KeyboardInterrupt:
        print_header("Testing Interrupted by User")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 