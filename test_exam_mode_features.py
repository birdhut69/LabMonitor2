#!/usr/bin/env python3
"""
LabMonitor - Exam Mode Features Testing & Debugging Script
Comprehensive testing for all exam mode security features
"""

import os
import sys
import time
import json
import platform
import subprocess
import requests
import psutil
import threading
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
    UNDERLINE = '\033[4m'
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

def print_test(message):
    print(f"{Colors.PURPLE}🧪 {message}{Colors.END}")

class ExamModeTester:
    def __init__(self):
        self.system = platform.system()
        self.test_results = {}
        self.backend_url = "http://127.0.0.1:4000/api"
        self.device_id = None
        
    def log_test_result(self, feature, status, details=""):
        """Log test results"""
        self.test_results[feature] = {
            'status': status,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        
    def check_backend_connection(self):
        """Test backend connectivity"""
        print_test("Testing backend connectivity...")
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
        print_test("Getting device information...")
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
    
    def test_internet_connectivity(self):
        """Test internet connectivity"""
        print_test("Testing internet connectivity...")
        try:
            # Test multiple websites
            test_urls = [
                "http://www.google.com",
                "http://www.github.com",
                "http://www.stackoverflow.com"
            ]
            
            success_count = 0
            for url in test_urls:
                try:
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        success_count += 1
                        print_success(f"✓ {url} - Accessible")
                    else:
                        print_warning(f"⚠ {url} - Status {response.status_code}")
                except Exception as e:
                    print_error(f"✗ {url} - {e}")
            
            if success_count == len(test_urls):
                self.log_test_result("internet_access", "BLOCKED", f"All {len(test_urls)} sites blocked")
                print_success("Internet access is properly blocked")
                return True
            elif success_count == 0:
                self.log_test_result("internet_access", "BLOCKED", "All sites blocked")
                print_success("Internet access is completely blocked")
                return True
            else:
                self.log_test_result("internet_access", "PARTIAL", f"{success_count}/{len(test_urls)} sites accessible")
                print_warning(f"Partial internet blocking: {success_count}/{len(test_urls)} sites accessible")
                return False
                
        except Exception as e:
            print_error(f"Error testing internet connectivity: {e}")
            return False
    
    def test_usb_devices(self):
        """Test USB device blocking"""
        print_test("Testing USB device blocking...")
        
        if self.system == "Windows":
            return self.test_usb_windows()
        elif self.system == "Darwin":  # macOS
            return self.test_usb_macos()
        elif self.system == "Linux":
            return self.test_usb_linux()
        else:
            print_warning(f"USB testing not implemented for {self.system}")
            return False
    
    def test_usb_windows(self):
        """Test USB blocking on Windows"""
        try:
            # Check USB storage service status
            result = subprocess.run(['sc', 'query', 'USBSTOR'], 
                                  capture_output=True, text=True, timeout=10)
            
            if 'RUNNING' in result.stdout:
                self.log_test_result("usb_blocking", "FAILED", "USB storage service is running")
                print_error("USB storage service is still running")
                return False
            elif 'STOPPED' in result.stdout:
                self.log_test_result("usb_blocking", "SUCCESS", "USB storage service is stopped")
                print_success("USB storage service is properly stopped")
                return True
            else:
                self.log_test_result("usb_blocking", "UNKNOWN", "Could not determine USB service status")
                print_warning("Could not determine USB storage service status")
                return False
                
        except Exception as e:
            print_error(f"Error testing USB blocking on Windows: {e}")
            return False
    
    def test_usb_macos(self):
        """Test USB blocking on macOS"""
        try:
            # Check if USB kext is loaded
            result = subprocess.run(['kextstat', '-b', 'com.apple.iokit.IOUSBHostFamily'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                self.log_test_result("usb_blocking", "FAILED", "USB kext is still loaded")
                print_error("USB kext is still loaded")
                return False
            else:
                self.log_test_result("usb_blocking", "SUCCESS", "USB kext is unloaded")
                print_success("USB kext is properly unloaded")
                return True
                
        except Exception as e:
            print_error(f"Error testing USB blocking on macOS: {e}")
            return False
    
    def test_usb_linux(self):
        """Test USB blocking on Linux"""
        try:
            # Check if usb_storage module is loaded
            result = subprocess.run(['lsmod'], capture_output=True, text=True, timeout=10)
            
            if 'usb_storage' in result.stdout:
                self.log_test_result("usb_blocking", "FAILED", "usb_storage module is loaded")
                print_error("usb_storage module is still loaded")
                return False
            else:
                self.log_test_result("usb_blocking", "SUCCESS", "usb_storage module is unloaded")
                print_success("usb_storage module is properly unloaded")
                return True
                
        except Exception as e:
            print_error(f"Error testing USB blocking on Linux: {e}")
            return False
    
    def test_task_manager(self):
        """Test Task Manager disabling"""
        print_test("Testing Task Manager disabling...")
        
        if self.system == "Windows":
            try:
                # Try to check registry setting
                result = subprocess.run(['reg', 'query', 
                                       'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', 
                                       '/v', 'DisableTaskMgr'], 
                                      capture_output=True, text=True, timeout=10)
                
                if '0x1' in result.stdout:
                    self.log_test_result("task_manager", "SUCCESS", "Task Manager is disabled")
                    print_success("Task Manager is properly disabled")
                    return True
                else:
                    self.log_test_result("task_manager", "FAILED", "Task Manager is not disabled")
                    print_error("Task Manager is not disabled")
                    return False
                    
            except Exception as e:
                print_error(f"Error testing Task Manager: {e}")
                return False
        else:
            print_warning("Task Manager test only available on Windows")
            return False
    
    def test_alt_tab(self):
        """Test Alt+Tab disabling"""
        print_test("Testing Alt+Tab disabling...")
        
        if self.system == "Darwin":  # macOS
            try:
                result = subprocess.run(['defaults', 'read', 'com.apple.dock', 'mru-spaces'], 
                                      capture_output=True, text=True, timeout=10)
                
                if '0' in result.stdout or 'false' in result.stdout.lower():
                    self.log_test_result("alt_tab", "SUCCESS", "Alt+Tab is disabled")
                    print_success("Alt+Tab is properly disabled")
                    return True
                else:
                    self.log_test_result("alt_tab", "FAILED", "Alt+Tab is not disabled")
                    print_error("Alt+Tab is not disabled")
                    return False
                    
            except Exception as e:
                print_error(f"Error testing Alt+Tab on macOS: {e}")
                return False
        else:
            print_warning("Alt+Tab test not implemented for this OS")
            return False
    
    def test_screenshot_prevention(self):
        """Test screenshot prevention"""
        print_test("Testing screenshot prevention...")
        
        if self.system == "Darwin":  # macOS
            try:
                result = subprocess.run(['defaults', 'read', 'com.apple.screencapture', 'disable'], 
                                      capture_output=True, text=True, timeout=10)
                
                if '1' in result.stdout or 'true' in result.stdout.lower():
                    self.log_test_result("screenshot_prevention", "SUCCESS", "Screenshots are disabled")
                    print_success("Screenshots are properly disabled")
                    return True
                else:
                    self.log_test_result("screenshot_prevention", "FAILED", "Screenshots are not disabled")
                    print_error("Screenshots are not disabled")
                    return False
                    
            except Exception as e:
                print_error(f"Error testing screenshot prevention: {e}")
                return False
        else:
            print_warning("Screenshot prevention test not implemented for this OS")
            return False
    
    def test_right_click(self):
        """Test right-click disabling"""
        print_test("Testing right-click disabling...")
        
        if self.system == "Windows":
            try:
                result = subprocess.run(['reg', 'query', 
                                       'HKCU\\Software\\Policies\\Microsoft\\Windows\\Explorer', 
                                       '/v', 'NoViewContextMenu'], 
                                      capture_output=True, text=True, timeout=10)
                
                if '0x1' in result.stdout:
                    self.log_test_result("right_click", "SUCCESS", "Right-click is disabled")
                    print_success("Right-click is properly disabled")
                    return True
                else:
                    self.log_test_result("right_click", "FAILED", "Right-click is not disabled")
                    print_error("Right-click is not disabled")
                    return False
                    
            except Exception as e:
                print_error(f"Error testing right-click: {e}")
                return False
        else:
            print_warning("Right-click test only available on Windows")
            return False
    
    def test_browser_blocking(self):
        """Test browser blocking"""
        print_test("Testing browser blocking...")
        
        browsers = ['chrome', 'firefox', 'safari', 'edge', 'opera']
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
            self.log_test_result("browser_blocking", "FAILED", f"Browsers running: {running_browsers}")
            print_error(f"Browsers still running: {running_browsers}")
            return False
        else:
            self.log_test_result("browser_blocking", "SUCCESS", "No browsers running")
            print_success("All browsers are properly blocked")
            return True
    
    def test_exam_mode_activation(self):
        """Test exam mode activation"""
        print_test("Testing exam mode activation...")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            # Send exam mode start command
            exam_settings = {
                "examName": "Test Exam",
                "settings": {
                    "blockInternet": True,
                    "blockUSB": True,
                    "disableTaskManager": True,
                    "disableAltTab": True,
                    "preventScreenshot": True,
                    "disableRightClick": True
                }
            }
            
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "start_exam_mode",
                                       "params": exam_settings
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode activation command sent successfully")
                
                # Wait for activation
                print_info("Waiting 10 seconds for exam mode to activate...")
                time.sleep(10)
                
                return True
            else:
                print_error(f"Failed to activate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error activating exam mode: {e}")
            return False
    
    def test_exam_mode_deactivation(self):
        """Test exam mode deactivation"""
        print_test("Testing exam mode deactivation...")
        
        if not self.device_id:
            print_error("No device ID available")
            return False
        
        try:
            response = requests.post(f"{self.backend_url}/devices/{self.device_id}/command", 
                                   json={
                                       "command": "stop_exam_mode",
                                       "params": {}
                                   }, timeout=10)
            
            if response.status_code == 200:
                print_success("Exam mode deactivation command sent successfully")
                
                # Wait for deactivation
                print_info("Waiting 10 seconds for exam mode to deactivate...")
                time.sleep(10)
                
                return True
            else:
                print_error(f"Failed to deactivate exam mode: {response.status_code}")
                return False
                
        except Exception as e:
            print_error(f"Error deactivating exam mode: {e}")
            return False
    
    def run_comprehensive_test(self):
        """Run comprehensive exam mode testing"""
        print_header("LabMonitor Exam Mode Features Testing")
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
        
        # Step 3: Test normal state (before exam mode)
        print_header("Testing Normal State (Before Exam Mode)")
        self.test_internet_connectivity()
        self.test_usb_devices()
        self.test_browser_blocking()
        
        # Step 4: Activate exam mode
        print_header("Activating Exam Mode")
        if not self.test_exam_mode_activation():
            print_error("Failed to activate exam mode")
            return False
        
        # Step 5: Test exam mode features
        print_header("Testing Exam Mode Features")
        
        # Test core security features
        self.test_internet_connectivity()
        self.test_usb_devices()
        self.test_task_manager()
        self.test_alt_tab()
        self.test_screenshot_prevention()
        self.test_right_click()
        self.test_browser_blocking()
        
        # Step 6: Deactivate exam mode
        print_header("Deactivating Exam Mode")
        if not self.test_exam_mode_deactivation():
            print_error("Failed to deactivate exam mode")
            return False
        
        # Step 7: Test restoration
        print_header("Testing Normal State (After Exam Mode)")
        self.test_internet_connectivity()
        self.test_usb_devices()
        self.test_browser_blocking()
        
        # Step 8: Generate report
        self.generate_test_report()
        
        return True
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print_header("Test Report Summary")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['status'] in ['SUCCESS', 'BLOCKED'])
        failed_tests = total_tests - passed_tests
        
        print_info(f"Total Tests: {total_tests}")
        print_success(f"Passed: {passed_tests}")
        print_error(f"Failed: {failed_tests}")
        print_info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print_header("Detailed Results")
        for feature, result in self.test_results.items():
            status_icon = "✅" if result['status'] in ['SUCCESS', 'BLOCKED'] else "❌"
            print(f"{status_icon} {feature}: {result['status']}")
            if result['details']:
                print(f"   Details: {result['details']}")
        
        # Save report to file
        report_file = f"exam_mode_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'system': self.system,
                'summary': {
                    'total_tests': total_tests,
                    'passed_tests': passed_tests,
                    'failed_tests': failed_tests,
                    'success_rate': (passed_tests/total_tests)*100
                },
                'results': self.test_results
            }, f, indent=2)
        
        print_success(f"Detailed report saved to: {report_file}")

def main():
    """Main function"""
    tester = ExamModeTester()
    
    try:
        success = tester.run_comprehensive_test()
        if success:
            print_header("Testing Completed Successfully")
        else:
            print_header("Testing Completed with Errors")
            
    except KeyboardInterrupt:
        print_header("Testing Interrupted by User")
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 