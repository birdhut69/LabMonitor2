#!/usr/bin/env python3
"""
LabMonitor - USB & Internet Blocking Debug Script
Focused debugging for USB and Internet blocking features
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

def print_debug(message):
    print(f"{Colors.PURPLE}🔍 {message}{Colors.END}")

class USBInternetDebugger:
    def __init__(self):
        self.system = platform.system()
        self.backend_url = "http://127.0.0.1:4000/api"
        self.device_id = None
        self.debug_results = {}
        
    def log_debug_result(self, feature, status, details="", command_output=""):
        """Log debug results"""
        self.debug_results[feature] = {
            'status': status,
            'details': details,
            'command_output': command_output,
            'timestamp': datetime.now().isoformat()
        }
    
    def check_backend_connection(self):
        """Check backend connectivity"""
        print_debug("Checking backend connectivity...")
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
        print_debug("Getting device information...")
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
    
    def debug_usb_blocking_windows(self):
        """Debug USB blocking on Windows"""
        print_header("Debugging USB Blocking on Windows")
        
        # Check USB storage service status
        print_debug("Checking USB storage service status...")
        try:
            result = subprocess.run(['sc', 'query', 'USBSTOR'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info(f"USBSTOR Service Status:")
            print(f"Return Code: {result.returncode}")
            print(f"Output: {result.stdout}")
            
            if 'RUNNING' in result.stdout:
                self.log_debug_result("usb_service_status", "RUNNING", "USB storage service is running", result.stdout)
                print_error("USB storage service is still running")
                
                # Try to stop the service
                print_debug("Attempting to stop USB storage service...")
                stop_result = subprocess.run(['sc', 'stop', 'USBSTOR'], 
                                           capture_output=True, text=True, timeout=10)
                print_info(f"Stop command result: {stop_result.stdout}")
                
                return False
            elif 'STOPPED' in result.stdout:
                self.log_debug_result("usb_service_status", "STOPPED", "USB storage service is stopped", result.stdout)
                print_success("USB storage service is properly stopped")
                return True
            else:
                self.log_debug_result("usb_service_status", "UNKNOWN", "Could not determine status", result.stdout)
                print_warning("Could not determine USB storage service status")
                return False
                
        except Exception as e:
            print_error(f"Error checking USB service: {e}")
            return False
    
    def debug_usb_blocking_macos(self):
        """Debug USB blocking on macOS"""
        print_header("Debugging USB Blocking on macOS")
        
        # Check USB kext status
        print_debug("Checking USB kext status...")
        try:
            result = subprocess.run(['kextstat', '-b', 'com.apple.iokit.IOUSBHostFamily'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info(f"USB Kext Status:")
            print(f"Return Code: {result.returncode}")
            print(f"Output: {result.stdout}")
            
            if result.returncode == 0:
                self.log_debug_result("usb_kext_status", "LOADED", "USB kext is loaded", result.stdout)
                print_error("USB kext is still loaded")
                
                # Try to unload the kext
                print_debug("Attempting to unload USB kext...")
                unload_result = subprocess.run(['sudo', 'kextunload', '-b', 'com.apple.iokit.IOUSBHostFamily'], 
                                             capture_output=True, text=True, timeout=10)
                print_info(f"Unload command result: {unload_result.stdout}")
                
                return False
            else:
                self.log_debug_result("usb_kext_status", "UNLOADED", "USB kext is unloaded", result.stdout)
                print_success("USB kext is properly unloaded")
                return True
                
        except Exception as e:
            print_error(f"Error checking USB kext: {e}")
            return False
    
    def debug_usb_blocking_linux(self):
        """Debug USB blocking on Linux"""
        print_header("Debugging USB Blocking on Linux")
        
        # Check usb_storage module
        print_debug("Checking usb_storage module...")
        try:
            result = subprocess.run(['lsmod'], capture_output=True, text=True, timeout=10)
            
            print_info(f"Loaded Modules:")
            print(f"Return Code: {result.returncode}")
            
            if 'usb_storage' in result.stdout:
                self.log_debug_result("usb_module_status", "LOADED", "usb_storage module is loaded", result.stdout)
                print_error("usb_storage module is still loaded")
                
                # Try to remove the module
                print_debug("Attempting to remove usb_storage module...")
                remove_result = subprocess.run(['sudo', 'modprobe', '-r', 'usb_storage'], 
                                             capture_output=True, text=True, timeout=10)
                print_info(f"Remove command result: {remove_result.stdout}")
                
                return False
            else:
                self.log_debug_result("usb_module_status", "UNLOADED", "usb_storage module is unloaded", result.stdout)
                print_success("usb_storage module is properly unloaded")
                return True
                
        except Exception as e:
            print_error(f"Error checking USB module: {e}")
            return False
    
    def debug_internet_blocking(self):
        """Debug internet blocking"""
        print_header("Debugging Internet Blocking")
        
        # Test multiple websites with detailed output
        test_urls = [
            "http://www.google.com",
            "http://www.github.com",
            "http://www.stackoverflow.com",
            "http://www.facebook.com",
            "http://www.youtube.com"
        ]
        
        print_debug("Testing internet connectivity to multiple sites...")
        
        results = {}
        for url in test_urls:
            try:
                print_debug(f"Testing {url}...")
                response = requests.get(url, timeout=5)
                results[url] = {
                    'status_code': response.status_code,
                    'accessible': True,
                    'error': None
                }
                print_success(f"✓ {url} - Status {response.status_code}")
            except requests.exceptions.ConnectionError as e:
                results[url] = {
                    'status_code': None,
                    'accessible': False,
                    'error': 'ConnectionError'
                }
                print_error(f"✗ {url} - Connection Error")
            except requests.exceptions.Timeout as e:
                results[url] = {
                    'status_code': None,
                    'accessible': False,
                    'error': 'Timeout'
                }
                print_error(f"✗ {url} - Timeout")
            except Exception as e:
                results[url] = {
                    'status_code': None,
                    'accessible': False,
                    'error': str(e)
                }
                print_error(f"✗ {url} - {e}")
        
        # Analyze results
        accessible_count = sum(1 for result in results.values() if result['accessible'])
        total_count = len(results)
        
        if accessible_count == 0:
            self.log_debug_result("internet_blocking", "COMPLETE", "All sites blocked", json.dumps(results))
            print_success("Internet access is completely blocked")
            return True
        elif accessible_count == total_count:
            self.log_debug_result("internet_blocking", "NONE", "All sites accessible", json.dumps(results))
            print_error("Internet access is not blocked")
            return False
        else:
            self.log_debug_result("internet_blocking", "PARTIAL", f"{accessible_count}/{total_count} sites accessible", json.dumps(results))
            print_warning(f"Partial internet blocking: {accessible_count}/{total_count} sites accessible")
            return False
    
    def debug_firewall_rules(self):
        """Debug firewall rules"""
        print_header("Debugging Firewall Rules")
        
        if self.system == "Windows":
            return self.debug_firewall_windows()
        elif self.system == "Darwin":  # macOS
            return self.debug_firewall_macos()
        elif self.system == "Linux":
            return self.debug_firewall_linux()
        else:
            print_warning(f"Firewall debugging not implemented for {self.system}")
            return False
    
    def debug_firewall_windows(self):
        """Debug Windows firewall rules"""
        print_debug("Checking Windows firewall rules...")
        try:
            result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("Windows Firewall Status:")
            print(result.stdout)
            
            # Check specific firewall policies
            policy_result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles', 'firewallpolicy'], 
                                         capture_output=True, text=True, timeout=10)
            
            print_info("Firewall Policies:")
            print(policy_result.stdout)
            
            self.log_debug_result("firewall_status", "CHECKED", "Firewall status retrieved", result.stdout + "\n" + policy_result.stdout)
            return True
            
        except Exception as e:
            print_error(f"Error checking Windows firewall: {e}")
            return False
    
    def debug_firewall_macos(self):
        """Debug macOS firewall rules"""
        print_debug("Checking macOS firewall rules...")
        try:
            result = subprocess.run(['sudo', 'pfctl', '-s', 'rules'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("macOS PF Firewall Rules:")
            print(result.stdout)
            
            # Check PF status
            status_result = subprocess.run(['sudo', 'pfctl', '-s', 'info'], 
                                         capture_output=True, text=True, timeout=10)
            
            print_info("PF Status:")
            print(status_result.stdout)
            
            self.log_debug_result("firewall_status", "CHECKED", "Firewall status retrieved", result.stdout + "\n" + status_result.stdout)
            return True
            
        except Exception as e:
            print_error(f"Error checking macOS firewall: {e}")
            return False
    
    def debug_firewall_linux(self):
        """Debug Linux firewall rules"""
        print_debug("Checking Linux firewall rules...")
        try:
            result = subprocess.run(['sudo', 'iptables', '-L', '-n'], 
                                  capture_output=True, text=True, timeout=10)
            
            print_info("Linux iptables Rules:")
            print(result.stdout)
            
            # Check iptables status
            status_result = subprocess.run(['sudo', 'iptables', '-S'], 
                                         capture_output=True, text=True, timeout=10)
            
            print_info("iptables Status:")
            print(status_result.stdout)
            
            self.log_debug_result("firewall_status", "CHECKED", "Firewall status retrieved", result.stdout + "\n" + status_result.stdout)
            return True
            
        except Exception as e:
            print_error(f"Error checking Linux firewall: {e}")
            return False
    
    def test_exam_mode_activation(self):
        """Test exam mode activation"""
        print_header("Testing Exam Mode Activation")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            # Send exam mode start command with focus on USB and Internet blocking
            exam_settings = {
                "examName": "USB & Internet Blocking Test",
                "settings": {
                    "blockInternet": True,
                    "blockUSB": True,
                    "disableTaskManager": False,
                    "disableAltTab": False,
                    "preventScreenshot": False,
                    "disableRightClick": False
                }
            }
            
            print_debug("Sending exam mode activation command...")
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "start_exam_mode",
                                       "params": exam_settings
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode activation command sent successfully")
                
                # Wait for activation
                print_info("Waiting 15 seconds for exam mode to activate...")
                time.sleep(15)
                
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
            print_debug("Sending exam mode deactivation command...")
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "stop_exam_mode",
                                       "params": {}
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode deactivation command sent successfully")
                
                # Wait for deactivation
                print_info("Waiting 15 seconds for exam mode to deactivate...")
                time.sleep(15)
                
                return True
            else:
                print_error(f"Failed to deactivate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error deactivating exam mode: {e}")
            return False
    
    def run_comprehensive_debug(self):
        """Run comprehensive debugging"""
        print_header("LabMonitor USB & Internet Blocking Debug")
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
        
        # Step 3: Test normal state
        print_header("Testing Normal State (Before Exam Mode)")
        self.debug_internet_blocking()
        self.debug_firewall_rules()
        
        if self.system == "Windows":
            self.debug_usb_blocking_windows()
        elif self.system == "Darwin":
            self.debug_usb_blocking_macos()
        elif self.system == "Linux":
            self.debug_usb_blocking_linux()
        
        # Step 4: Activate exam mode
        print_header("Activating Exam Mode")
        if not self.test_exam_mode_activation():
            print_error("Failed to activate exam mode")
            return False
        
        # Step 5: Test exam mode state
        print_header("Testing Exam Mode State")
        self.debug_internet_blocking()
        self.debug_firewall_rules()
        
        if self.system == "Windows":
            self.debug_usb_blocking_windows()
        elif self.system == "Darwin":
            self.debug_usb_blocking_macos()
        elif self.system == "Linux":
            self.debug_usb_blocking_linux()
        
        # Step 6: Deactivate exam mode
        print_header("Deactivating Exam Mode")
        if not self.test_exam_mode_deactivation():
            print_error("Failed to deactivate exam mode")
            return False
        
        # Step 7: Test restoration
        print_header("Testing Normal State (After Exam Mode)")
        self.debug_internet_blocking()
        self.debug_firewall_rules()
        
        if self.system == "Windows":
            self.debug_usb_blocking_windows()
        elif self.system == "Darwin":
            self.debug_usb_blocking_macos()
        elif self.system == "Linux":
            self.debug_usb_blocking_linux()
        
        # Step 8: Generate debug report
        self.generate_debug_report()
        
        return True
    
    def generate_debug_report(self):
        """Generate comprehensive debug report"""
        print_header("Debug Report Summary")
        
        # Save detailed report to file
        report_file = f"usb_internet_debug_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'system': self.system,
                'debug_results': self.debug_results
            }, f, indent=2)
        
        print_success(f"Detailed debug report saved to: {report_file}")
        
        # Print summary
        print_header("Debug Results Summary")
        for feature, result in self.debug_results.items():
            status_icon = "✅" if result['status'] in ['STOPPED', 'UNLOADED', 'COMPLETE'] else "❌"
            print(f"{status_icon} {feature}: {result['status']}")
            if result['details']:
                print(f"   Details: {result['details']}")

def main():
    """Main function"""
    debugger = USBInternetDebugger()
    
    try:
        success = debugger.run_comprehensive_debug()
        if success:
            print_header("Debugging Completed Successfully")
        else:
            print_header("Debugging Completed with Errors")
            
    except KeyboardInterrupt:
        print_header("Debugging Interrupted by User")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 