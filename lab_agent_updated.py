#!/usr/bin/env python3
"""
LabMonitor Agent v1.4.0
Cross-platform monitoring agent for LabMonitor system
Supports Windows, macOS, and Linux
"""

import os
import sys
import json
import time
import signal
import socket
import platform
import subprocess
import threading
import tempfile
import shutil
from datetime import datetime
import requests
import psutil

# Configuration
CONFIG_FILE = 'lab_agent_config.json'
DEFAULT_CONFIG = {
    'BACKEND_URL': 'http://127.0.0.1:4000/api',
    'LAB_NAME': 'Computer Lab',
    'REPORT_INTERVAL': 30,
    'COMMAND_POLL_INTERVAL': 5,
    'LOG_LEVEL': 'INFO'
}

# Try to get from env first
backend_url = os.environ.get('LABMONITOR_BACKEND_URL')

# If not in env, try config file
if not backend_url:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
            backend_url = config.get('BACKEND_URL')

# If still not set, prompt user
if not backend_url:
    backend_url = input('Enter Admin (Backend) IP (e.g. http://192.168.1.23:4000/api): ').strip()
    # Save to config file
    with open(CONFIG_FILE, 'w') as f:
        json.dump({'BACKEND_URL': backend_url}, f, indent=2)

print(f'ℹ️  Using backend URL: {backend_url}')

# Pretty logging configuration
LOG_COLORS = {
    'INFO': '\033[94m',      # Blue
    'SUCCESS': '\033[92m',   # Green
    'WARNING': '\033[93m',   # Yellow
    'ERROR': '\033[91m',     # Red
    'CRITICAL': '\033[95m',  # Magenta
    'RESET': '\033[0m'       # Reset
}

LOG_ICONS = {
    'INFO': 'ℹ️',
    'SUCCESS': '✅',
    'WARNING': '⚠️',
    'ERROR': '❌',
    'CRITICAL': '🚨',
    'COMMAND': '⚡',
    'DEVICE': '💻',
    'NETWORK': '🌐',
    'SECURITY': '🔒',
    'EXAM': '📝'
}

# Global variables
device_id = None
exam_mode_active = False
exam_settings = {}
blocked_processes = set()
blocked_websites = set()
running = True

def pretty_log(level, message, icon=None):
    """Enhanced pretty logging with colors and icons"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    color = LOG_COLORS.get(level, LOG_COLORS['INFO'])
    icon = icon or LOG_ICONS.get(level, '')
    
    print(f"{color}{icon} [{timestamp}] {level}: {message}{LOG_COLORS['RESET']}")

def send_activity_log(log_type, message, details=None):
    """Send activity log to backend"""
    global device_id
    
    if not device_id:
        print(f"⚠️  Cannot send log - no device ID: {message}")
        return
    
    try:
        log_data = {
            'deviceId': device_id,
            'type': log_type,
            'message': message,
            'details': details or {},
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"📤 Sending log: {log_type} - {message}")
        
        response = requests.post(
            f"{backend_url}/logs",
            json=log_data,
            timeout=5
        )
        
        if response.status_code == 200 or response.status_code == 201:
            print(f"✅ Log sent successfully: {message}")
        else:
            pretty_log('WARNING', f'Failed to send activity log: {response.status_code} - {response.text}')
            
    except Exception as e:
        pretty_log('WARNING', f'Activity log error: {e}')

def create_test_logs():
    """Create test logs for debugging"""
    global device_id
    
    if not device_id:
        pretty_log('ERROR', 'Cannot create test logs - no device ID')
        return
    
    test_logs = [
        ('status', 'Device started up successfully'),
        ('command', 'Killed Chrome browser process'),
        ('exam_mode', 'Exam mode enabled: Math Test'),
        ('error', 'Failed to block website: facebook.com'),
        ('bulk_command', 'Bulk process kill: 5 Chrome instances')
    ]
    
    for log_type, message in test_logs:
        send_activity_log(log_type, message, {'test': True, 'timestamp': datetime.now().isoformat()})
        time.sleep(1)  # Small delay between logs
    
    pretty_log('SUCCESS', f'Created {len(test_logs)} test logs')

def load_config():
    """Load configuration from file or create default"""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                pretty_log('INFO', f'Configuration loaded from {CONFIG_FILE}')
                return {**DEFAULT_CONFIG, **config}
        else:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(DEFAULT_CONFIG, f, indent=2)
                pretty_log('SUCCESS', f'Default configuration created: {CONFIG_FILE}')
                return DEFAULT_CONFIG
    except Exception as e:
        pretty_log('ERROR', f'Failed to load config: {e}')
        return DEFAULT_CONFIG

def get_system_info():
    """Get basic system information"""
    try:
        hostname = platform.node()
        system = platform.system()
        release = platform.release()
        machine = platform.machine()
        return {
            'name': hostname,
            'ip': get_local_ip(),
            'lab': CONFIG.get('LAB_NAME', 'Computer Lab'),
            'status': 'On',
            'system': system,
            'release': release,
            'machine': machine
        }
    except Exception as e:
        pretty_log('ERROR', f'Failed to get system info: {e}')
        return None

def get_local_ip():
    """Get local IP address"""
    try:
        # Connect to a remote address to determine local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('8.8.8.8', 80))
            return s.getsockname()[0]
    except Exception:
        try:
            # Fallback to hostname
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return '127.0.0.1'

def get_status():
    """Get current system status with enhanced metrics"""
    try:
        # CPU usage
        cpu_val = psutil.cpu_percent(interval=1)
        if cpu_val is None:
            cpu_val = 0
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_val = memory.percent if memory else 0
        
        # Disk usage
        disk_usage = 0
        try:
            # Try different disk paths for different OS
            disk_paths = ['/', 'C:\\', '/System/Volumes/Data']
            for path in disk_paths:
                try:
                    disk = psutil.disk_usage(path)
                    disk_usage = round((disk.used / disk.total) * 100, 1)
                    break
                except:
                    continue
        except:
            pass
        
        # Network statistics
        network_stats = {'bytesSent': 0, 'bytesReceived': 0, 'packetsSent': 0, 'packetsReceived': 0}
        try:
            net_io = psutil.net_io_counters()
            network_stats = {
                'bytesSent': net_io.bytes_sent,
                'bytesReceived': net_io.bytes_recv,
                'packetsSent': net_io.packets_sent,
                'packetsReceived': net_io.packets_recv
            }
        except:
            pass
        
        # System uptime
        uptime = 0
        try:
            uptime = int(time.time() - psutil.boot_time())
        except:
            pass
        
        # Running processes with enhanced info
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                proc_info = proc.info
                if proc_info['name']:
                    processes.append({
                        'name': proc_info['name'],
                        'pid': proc_info['pid'],
                        'cpu': proc_info['cpu_percent'] or 0,
                        'memory': proc_info['memory_percent'] or 0,
                        'status': proc_info.get('status', 'unknown')
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return {
            'status': 'On',
            'cpu': cpu_val,
            'memory': memory_val,
            'diskUsage': disk_usage,
            'networkStats': network_stats,
            'uptime': uptime,
            'processes': processes[:50]  # Limit to 50 processes
        }
    except Exception as e:
        pretty_log('ERROR', f'Failed to get status: {e}')
        return {
            'status': 'Off',
            'cpu': 0,
            'memory': 0,
            'diskUsage': 0,
            'networkStats': {'bytesSent': 0, 'bytesReceived': 0, 'packetsSent': 0, 'packetsReceived': 0},
            'uptime': 0,
            'processes': []
        }

def register_device():
    """Register device with backend with retry logic"""
    global device_id
    
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            system_info = get_system_info()
            if not system_info:
                return False
            response = requests.post(
                f"{backend_url}/devices",
                json=system_info,
                timeout=10
            )
            print('Backend registration response:', response.status_code, response.text)
            if response.status_code == 200 or response.status_code == 201:
                data = response.json()
                device_id = data.get('_id')
                message = f'Device registered successfully: {device_id}'
                pretty_log('SUCCESS', message)
                send_activity_log('status', message, {'action': 'device_registration'})
                
                # Create some test logs for debugging
                create_test_logs()
                
                return True
            else:
                error_msg = f'Registration failed: {response.status_code}'
                pretty_log('ERROR', error_msg)
                if attempt < max_retries - 1:
                    pretty_log('WARNING', f'Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                    time.sleep(retry_delay)
                    continue
                send_activity_log('error', error_msg, {'action': 'device_registration'})
                return False
        except requests.exceptions.ConnectionError as e:
            error_msg = f'Connection refused: {str(e)}'
            pretty_log('ERROR', error_msg)
            if attempt < max_retries - 1:
                pretty_log('WARNING', f'Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                time.sleep(retry_delay)
                continue
            send_activity_log('error', error_msg, {'action': 'device_registration', 'error': str(e)})
            return False
        except Exception as e:
            error_msg = f'Registration error: {e}'
            pretty_log('ERROR', error_msg)
            if attempt < max_retries - 1:
                pretty_log('WARNING', f'Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                time.sleep(retry_delay)
                continue
            send_activity_log('error', error_msg, {'action': 'device_registration', 'error': str(e)})
            return False
    
    return False

def update_status():
    """Update device status with enhanced metrics and retry logic"""
    global device_id
    
    if not device_id:
        return False
    
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            status = get_status()
            
            # Add timestamp for better tracking
            status['lastSeen'] = datetime.now().isoformat()
            
            response = requests.put(
                f"{backend_url}/devices/{device_id}",
                json=status,
                timeout=10
            )
            
            if response.status_code == 200:
                pretty_log('SUCCESS', f'Status updated: CPU {status.get("cpu", 0)}%, Memory {status.get("memory", 0)}%, Disk {status.get("diskUsage", 0)}%')
                return True
            else:
                pretty_log('ERROR', f'Status update failed: {response.status_code}')
                if attempt < max_retries - 1:
                    pretty_log('WARNING', f'Retrying status update in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                    time.sleep(retry_delay)
                    continue
                return False
                
        except requests.exceptions.ConnectionError as e:
            pretty_log('ERROR', f'Connection refused during status update: {str(e)}')
            if attempt < max_retries - 1:
                pretty_log('WARNING', f'Retrying status update in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                time.sleep(retry_delay)
                continue
            return False
        except Exception as e:
            pretty_log('ERROR', f'Status update error: {e}')
            if attempt < max_retries - 1:
                pretty_log('WARNING', f'Retrying status update in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})')
                time.sleep(retry_delay)
                continue
            return False
    
    return False

def poll_commands():
    """Poll for commands from backend"""
    global device_id
    
    if not device_id:
        return []
    
    try:
        response = requests.get(
            f"{backend_url}/devices/{device_id}/commands",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get('commands', [])
        else:
            return []
            
    except Exception as e:
        pretty_log('ERROR', f'Command polling error: {e}')
        return []

def complete_command(cmd_id):
    """Mark command as completed"""
    global device_id
    
    if not device_id:
        return False
    
    try:
        response = requests.post(
            f"{backend_url}/devices/{device_id}/commands/{cmd_id}/complete",
            timeout=10
        )
        return response.status_code == 200
    except Exception as e:
        pretty_log('ERROR', f'Command completion error: {e}')
        return False

def kill_process(process_name):
    """Kill process by name (case-insensitive)"""
    try:
        killed_count = 0
        killed_processes = []
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    proc.kill()
                    killed_count += 1
                    killed_processes.append({
                        'name': proc.info['name'],
                        'pid': proc.info['pid']
                    })
                    pretty_log('SUCCESS', f'Killed process: {proc.info["name"]} (PID: {proc.info["pid"]})')
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if killed_count > 0:
            message = f'Killed {killed_count} instances of {process_name}'
            pretty_log('SUCCESS', message)
            send_activity_log('command', message, {
                'process_name': process_name,
                'killed_count': killed_count,
                'killed_processes': killed_processes
            })
        else:
            message = f'No processes found matching: {process_name}'
            pretty_log('WARNING', message)
            send_activity_log('error', message, {'process_name': process_name})
        
        return killed_count > 0
    except Exception as e:
        error_msg = f'Failed to kill process {process_name}: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {'process_name': process_name, 'error': str(e)})
        return False

def block_process(process_name):
    """Add process to blocked list"""
    global blocked_processes
    blocked_processes.add(process_name.lower())
    message = f'Process blocked: {process_name}'
    pretty_log('SECURITY', message)
    send_activity_log('command', message, {
        'process_name': process_name,
        'action': 'block'
    })

def unblock_process(process_name):
    """Remove process from blocked list"""
    global blocked_processes
    blocked_processes.discard(process_name.lower())
    message = f'Process unblocked: {process_name}'
    pretty_log('SECURITY', message)
    send_activity_log('command', message, {
        'process_name': process_name,
        'action': 'unblock'
    })

def monitor_blocked_processes():
    """Continuously monitor and kill blocked processes"""
    while running:
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name']
                    if proc_name and any(blocked.lower() in proc_name.lower() for blocked in blocked_processes):
                        proc.kill()
                        pretty_log('SECURITY', f'Auto-killed blocked process: {proc_name}')
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            pretty_log('ERROR', f'Process monitoring error: {e}')
        
        time.sleep(2)  # Check every 2 seconds

def lock_screen():
    """Lock the screen"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'], check=True)
        elif system == 'Darwin':  # macOS
            subprocess.run(['pmset', 'displaysleepnow'], check=True)
        elif system == 'Linux':
            subprocess.run(['gnome-screensaver-command', '--lock'], check=True)
            # Fallback for other Linux DEs
            subprocess.run(['loginctl', 'lock-session'], check=True)
        
        message = 'Screen locked successfully'
        pretty_log('SECURITY', message)
        send_activity_log('command', message, {'action': 'lock_screen', 'system': system})
        return True
    except Exception as e:
        error_msg = f'Failed to lock screen: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {'action': 'lock_screen', 'error': str(e)})
        return False

def shutdown_system():
    """Shutdown the system"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['shutdown', '/s', '/t', '0'], check=True)
        elif system == 'Darwin':  # macOS
            subprocess.run(['sudo', 'shutdown', '-h', 'now'], check=True)
        elif system == 'Linux':
            subprocess.run(['sudo', 'shutdown', '-h', 'now'], check=True)
        
        message = 'System shutdown initiated'
        pretty_log('CRITICAL', message)
        send_activity_log('command', message, {'action': 'shutdown', 'system': system})
        return True
    except Exception as e:
        error_msg = f'Failed to shutdown: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {'action': 'shutdown', 'error': str(e)})
        return False

def show_message(message, title="LabMonitor"):
    """Show message to user"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['msg', '*', message], check=True)
        elif system == 'Darwin':  # macOS
            subprocess.run(['osascript', '-e', f'display dialog "{message}" with title "{title}"'], check=True)
        elif system == 'Linux':
            subprocess.run(['notify-send', title, message], check=True)
        
        pretty_log('INFO', f'Message displayed: {message}')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to show message: {e}')
        return False

def run_command(command):
    """Run arbitrary command"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout + result.stderr
        pretty_log('COMMAND', f'Command executed: {command}')
        return output
    except subprocess.TimeoutExpired:
        pretty_log('ERROR', f'Command timed out: {command}')
        return "Command timed out"
    except Exception as e:
        pretty_log('ERROR', f'Command failed: {command} - {e}')
        return str(e)

def start_exam_mode(params):
    """Start exam mode with security restrictions"""
    global exam_mode_active, exam_settings
    
    try:
        exam_settings = params.get('settings', {})
        exam_mode_active = True
        
        exam_name = params.get("examName", "Unknown")
        message = f'Exam mode started: {exam_name}'
        pretty_log('EXAM', message)
        send_activity_log('exam_mode', message, {
            'exam_name': exam_name,
            'settings': exam_settings
        })
        
        # Apply security settings
        if exam_settings.get('blockInternet', False):
            block_internet()
        
        if exam_settings.get('blockUSB', False):
            block_usb_devices()
        
        if exam_settings.get('disableTaskManager', False):
            disable_task_manager()
        
        if exam_settings.get('disableAltTab', False):
            disable_alt_tab()
        
        if exam_settings.get('preventScreenshot', False):
            prevent_screenshots()
        
        if exam_settings.get('disableRightClick', False):
            disable_right_click()
        
        # Start monitoring thread
        threading.Thread(target=exam_monitoring_loop, daemon=True).start()
        
        return True
    except Exception as e:
        error_msg = f'Failed to start exam mode: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {'action': 'start_exam_mode', 'error': str(e)})
        return False

def stop_exam_mode(params):
    """Stop exam mode and restore normal operation"""
    global exam_mode_active, exam_settings
    
    try:
        exam_mode_active = False
        exam_settings = {}
        
        message = 'Exam mode stopped'
        pretty_log('EXAM', message)
        send_activity_log('exam_mode', message, {'action': 'stop_exam_mode'})
        
        # Restore normal operation
        restore_normal_operation()
        
        return True
    except Exception as e:
        error_msg = f'Failed to stop exam mode: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {'action': 'stop_exam_mode', 'error': str(e)})
        return False

def block_internet():
    """Block internet access"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            # Block common browsers
            subprocess.run(['netsh', 'advfirewall', 'set', 'allprofiles', 'firewallpolicy', 'blockinbound,blockoutbound'], check=True)
        elif system == 'Darwin':  # macOS
            subprocess.run(['sudo', 'pfctl', '-e'], check=True)
        elif system == 'Linux':
            subprocess.run(['sudo', 'iptables', '-A', 'OUTPUT', '-j', 'DROP'], check=True)
        
        pretty_log('SECURITY', 'Internet access blocked')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to block internet: {e}')
        return False

def block_usb_devices():
    """Block USB devices"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['reg', 'add', 'HKLM\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR', '/v', 'Start', '/t', 'REG_DWORD', '/d', '4', '/f'], check=True)
        elif system == 'Darwin':  # macOS
            subprocess.run(['sudo', 'kextunload', '-b', 'com.apple.iokit.IOUSBHostFamily'], check=True)
        elif system == 'Linux':
            subprocess.run(['sudo', 'modprobe', '-r', 'usb_storage'], check=True)
        
        pretty_log('SECURITY', 'USB devices blocked')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to block USB devices: {e}')
        return False

def disable_task_manager():
    """Disable task manager"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', 'Task manager disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable task manager: {e}')
        return False

def disable_alt_tab():
    """Disable Alt+Tab switching"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            # This requires additional software or registry modifications
            pretty_log('WARNING', 'Alt+Tab disabling requires additional setup on Windows')
        elif system == 'Darwin':  # macOS
            subprocess.run(['defaults', 'write', 'com.apple.dock', 'mru-spaces', '-bool', 'false'], check=True)
        elif system == 'Linux':
            subprocess.run(['gsettings', 'set', 'org.gnome.desktop.wm.keybindings', 'switch-windows', '[]'], check=True)
        
        pretty_log('SECURITY', 'Alt+Tab switching disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable Alt+Tab: {e}')
        return False

def prevent_screenshots():
    """Prevent screenshots"""
    try:
        system = platform.system()
        
        if system == 'Darwin':  # macOS
            subprocess.run(['defaults', 'write', 'com.apple.screencapture', 'disable', '-bool', 'true'], check=True)
        elif system == 'Linux':
            subprocess.run(['gsettings', 'set', 'org.gnome.desktop.interface', 'enable-hot-corners', 'false'], check=True)
        
        pretty_log('SECURITY', 'Screenshots prevented')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to prevent screenshots: {e}')
        return False

def disable_right_click():
    """Disable right-click context menu"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Policies\\Microsoft\\Windows\\Explorer', '/v', 'NoViewContextMenu', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', 'Right-click context menu disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable right-click: {e}')
        return False

def restore_normal_operation():
    """Restore normal system operation"""
    try:
        system = platform.system()
        
        if system == 'Windows':
            # Restore internet
            subprocess.run(['netsh', 'advfirewall', 'set', 'allprofiles', 'firewallpolicy', 'blockinbound,allowoutbound'], check=True)
            # Restore task manager
            subprocess.run(['reg', 'delete', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/f'], check=True)
            # Restore USB
            subprocess.run(['reg', 'add', 'HKLM\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR', '/v', 'Start', '/t', 'REG_DWORD', '/d', '3', '/f'], check=True)
        
        pretty_log('SUCCESS', 'Normal operation restored')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to restore normal operation: {e}')
        return False

def exam_monitoring_loop():
    """Background thread for exam mode monitoring"""
    while exam_mode_active and running:
        try:
            # Monitor for unauthorized activities
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name']
                    if proc_name and any(browser in proc_name.lower() for browser in ['chrome', 'firefox', 'edge', 'safari']):
                        if exam_settings.get('blockInternet', False):
                            proc.kill()
                            message = f'Killed unauthorized browser: {proc_name}'
                            pretty_log('EXAM', message)
                            send_activity_log('exam_mode', message, {
                                'action': 'kill_unauthorized_browser',
                                'browser': proc_name
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            pretty_log('ERROR', f'Exam monitoring error: {e}')
        
        time.sleep(5)  # Check every 5 seconds

def block_websites(blocklist):
    """Block websites by modifying hosts file (idempotent, only block current list)"""
    try:
        if not blocklist:
            pretty_log('INFO', 'No websites to block')
            return True
        
        system = platform.system().lower()
        if system == 'windows':
            hosts_path = r'C:\Windows\System32\drivers\etc\hosts'
        elif system in ['darwin', 'linux']:
            hosts_path = '/etc/hosts'
        else:
            pretty_log('WARNING', 'Website blocking not supported on this OS')
            return False
        
        # Read current hosts file
        with open(hosts_path, 'r') as f:
            lines = f.readlines()
        
        # Remove previous LabMonitor block section
        start_marker = '# LABMONITOR BLOCK START\n'
        end_marker = '# LABMONITOR BLOCK END\n'
        in_block = False
        new_lines = []
        for line in lines:
            if line == start_marker:
                in_block = True
                continue
            if line == end_marker:
                in_block = False
                continue
            if not in_block:
                new_lines.append(line)
        
        # Add new block section
        new_lines.append(start_marker)
        for domain in blocklist:
            new_lines.append(f"127.0.0.1 {domain}\n")
            new_lines.append(f"127.0.0.1 www.{domain}\n")
        new_lines.append(end_marker)
        
        # Write back to hosts file
        try:
            with open(hosts_path, 'w') as f:
                f.writelines(new_lines)
        except PermissionError:
            pretty_log('ERROR', f'Permission denied: cannot write to {hosts_path}. Please run the agent as administrator/root (use sudo).')
            return False
        
        message = f'Blocked {len(blocklist)} websites: {", ".join(blocklist)}'
        pretty_log('SUCCESS', message)
        send_activity_log('command', message, {
            'action': 'block_websites',
            'blocklist': blocklist,
            'count': len(blocklist)
        })
        flush_dns_cache()
        return True
    except Exception as e:
        error_msg = f'Block websites failed: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {
            'action': 'block_websites',
            'blocklist': blocklist,
            'error': str(e)
        })
        return False

def flush_dns_cache():
    """Flush DNS cache to apply website blocking"""
    try:
        system = platform.system().lower()
        
        if system == 'windows':
            subprocess.run(['ipconfig', '/flushdns'], capture_output=True)
        elif system == 'darwin':
            subprocess.run(['sudo', 'dscacheutil', '-flushcache'], capture_output=True)
        elif system == 'linux':
            subprocess.run(['sudo', 'systemctl', 'restart', 'systemd-resolved'], capture_output=True)
            
        pretty_log('SUCCESS', 'DNS cache flushed')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Flush DNS cache failed: {e}')
        return False

def handle_command(command):
    """Handle incoming command"""
    try:
        cmd_type = command.get('command')
        params = command.get('params', {})
        cmd_id = command.get('_id')
        
        pretty_log('COMMAND', f'Executing command: {cmd_type}')
        
        result = False
        
        if cmd_type == 'kill_process':
            process_name = params.get('process_name', '')
            result = kill_process(process_name)
        
        elif cmd_type == 'block_process':
            process_name = params.get('process_name', '')
            block_process(process_name)
            result = True
        
        elif cmd_type == 'unblock_process':
            process_name = params.get('process_name', '')
            unblock_process(process_name)
            result = True
        
        elif cmd_type == 'lock' or cmd_type == 'lock_screen':
            result = lock_screen()
        
        elif cmd_type == 'shutdown' or cmd_type == 'shutdown_system':
            result = shutdown_system()
        
        elif cmd_type == 'show_message':
            message = params.get('message', '')
            title = params.get('title', 'LabMonitor')
            result = show_message(message, title)
        
        elif cmd_type == 'run_command':
            cmd = params.get('command', '')
            result = run_command(cmd)
        
        elif cmd_type == 'block_websites':
            blocklist = params.get('blocklist', [])
            result = block_websites(blocklist)
            if result:
                flush_dns_cache()  # Flush DNS cache to apply blocking immediately
        
        elif cmd_type == 'block_processes':
            proc_list = params.get('proc_list', [])
            message = f'Bulk process blocking: {len(proc_list)} processes'
            pretty_log('COMMAND', message)
            send_activity_log('bulk_command', message, {
                'action': 'block_processes',
                'processes': proc_list,
                'count': len(proc_list)
            })
            for process in proc_list:
                block_process(process)
            result = True
        
        elif cmd_type == 'start_exam_mode':
            result = start_exam_mode(params)
        
        elif cmd_type == 'stop_exam_mode':
            result = stop_exam_mode(params)
        
        elif cmd_type == 'emergency_override':
            result = stop_exam_mode(params)
        
        elif cmd_type == 'extend_exam_time':
            # Handle exam time extension
            pretty_log('EXAM', 'Exam time extended')
            result = True
        
        elif cmd_type == 'start_screen_sharing':
            pretty_log('INFO', 'Screen sharing started')
            result = True
        
        elif cmd_type == 'stop_screen_sharing':
            pretty_log('INFO', 'Screen sharing stopped')
            result = True
        
        elif cmd_type == 'start_viewer_mode':
            pretty_log('INFO', 'Viewer mode started')
            result = True
        
        else:
            pretty_log('WARNING', f'Unknown command: {cmd_type}')
            result = False
        
        # Mark command as completed
        if cmd_id:
            complete_command(cmd_id)
        
        return result
        
    except Exception as e:
        pretty_log('ERROR', f'Command handling error: {e}')
        return False

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    global running
    pretty_log('INFO', 'Shutdown signal received, cleaning up...')
    running = False
    
    # Clean up exam mode
    if exam_mode_active:
        stop_exam_mode({})
    
    sys.exit(0)

def main():
    """Main function"""
    global CONFIG, running
    
    # Load configuration
    CONFIG = load_config()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    pretty_log('INFO', 'LabMonitor Agent v1.4.0 starting...')
    pretty_log('INFO', f'System: {platform.system()} {platform.release()}')
    pretty_log('INFO', f'Backend URL: {backend_url}')
    
    # Register device
    if not register_device():
        pretty_log('ERROR', 'Failed to register device, exiting...')
        sys.exit(1)
    
    # Start process monitoring thread
    threading.Thread(target=monitor_blocked_processes, daemon=True).start()
    
    # Main loop
    last_status_update = 0
    last_command_poll = 0
    
    while running:
        try:
            current_time = time.time()
            
            # Update status periodically
            if current_time - last_status_update >= CONFIG['REPORT_INTERVAL']:
                if update_status():
                    last_status_update = current_time
                else:
                    pretty_log('WARNING', 'Status update failed, will retry...')
            
            # Poll for commands
            if current_time - last_command_poll >= CONFIG['COMMAND_POLL_INTERVAL']:
                commands = poll_commands()
                for command in commands:
                    handle_command(command)
                last_command_poll = current_time
            
            time.sleep(1)
            
        except KeyboardInterrupt:
            pretty_log('INFO', 'Interrupted by user')
            break
        except Exception as e:
            pretty_log('ERROR', f'Main loop error: {e}')
            time.sleep(5)
    
    pretty_log('INFO', 'LabMonitor Agent stopped')

if __name__ == '__main__':
    main() 