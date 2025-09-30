#!/usr/bin/env python3
"""
LabMonitor Agent - Production Version
A lightweight monitoring agent for LabMonitor system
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
import logging
from datetime import datetime
import requests
import psutil
import websocket
import base64
import io
from PIL import Image

# Import network discovery module
try:
    from network_discovery import NetworkDiscovery, discover_labmonitor_backends
except ImportError:
    NetworkDiscovery = None
    discover_labmonitor_backends = None

# ============================================================================
# CONFIGURATION
# ============================================================================

CONFIG_FILE = 'lab_agent_config.json'
DEFAULT_CONFIG = {
    # Core settings
    'BACKEND_URL': 'http://localhost:4000/api',
    'LAB_NAME': 'Default Lab',
    'REPORT_INTERVAL': 30,
    'COMMAND_POLL_INTERVAL': 5,
    'LOG_LEVEL': 'INFO',
    'RETRY_ATTEMPTS': 3,
    'RETRY_DELAY': 2,
    
    # Network discovery settings
    'AUTO_DISCOVER_BACKEND': True,
    'MDNS_DISCOVERY_ENABLED': True,
    'MDNS_DISCOVERY_TIMEOUT': 5.0,
    'BACKEND_DISCOVERY_PORTS': [4000, 3000, 5000, 8080],
    'BACKEND_DISCOVERY_TIMEOUT': 2,
    'BACKEND_DISCOVERY_RETRIES': 3,
    'OFFLINE_MODE': False,
    'OFFLINE_DATA_DIR': 'offline_data',
    
    # Resource protection
    'MAX_CPU_PERCENT': 95,
    'MAX_MEMORY_PERCENT': 95,
    'ENABLE_RESOURCE_PROTECTION': True,
    'PROCESS_SCAN_LIMIT': 100,
    
    # Screen viewing
    'SCREEN_VIEWING_INTERVAL': 5000,
    'SCREEN_VIEWING_QUALITY': 70,
    'SCREEN_VIEWING_MAX_SIZE': [800, 600],
    
    # Exam mode
    'EXAM_MONITORING_INTERVAL': 10,
    'EXAM_MODE_ENABLED': False,
    
    # Security features
    'ENABLE_PROCESS_BLOCKING': True,
    'ENABLE_WEBSITE_BLOCKING': True,
    'ENABLE_USB_CONTROL': True,
    'ENABLE_SCREENSHOT_PREVENTION': True,
    
    # Performance
    'AUTO_START': True,
    'UPDATE_CHECK': True,
    'HEARTBEAT_INTERVAL': 60
}

# ============================================================================
# LOGGING SYSTEM
# ============================================================================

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
    'EXAM': '📝',
    'HEARTBEAT': '💓'
}

def pretty_log(level, message, icon=None):
    """Enhanced pretty logging with colors and icons"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    color = LOG_COLORS.get(level, LOG_COLORS['INFO'])
    icon = icon or LOG_ICONS.get(level, '')
    
    print(f"{color}{icon} [{timestamp}] {level}: {message}{LOG_COLORS['RESET']}")

# ============================================================================
# GLOBAL VARIABLES
# ============================================================================

# Global state
IS_RUNNING = True
CONFIG = None
DEVICE_ID = None

# Threads
SCREEN_VIEWER_THREAD = None
BROADCAST_THREAD = None
COMMAND_THREAD = None

# Locks
STATUS_LOCK = threading.Lock()
LOGGING_LOCK = threading.Lock()

# Version
VERSION = "1.0.0"
USER_AGENT = f"LabMonitorAgent/{VERSION}"
screen_viewing_interval = 2000
screen_viewing_thread = None
screen_viewing_ws = None

# Broadcast mode variables
broadcast_mode_active = False
broadcast_id = None
broadcast_quality = 70
broadcast_interval = 2000
broadcast_ws = None
broadcast_thread = None
device_lock_active = False

# Exam mode state
exam_mode_active = False

# Process monitoring
current_proc_list = []
blocked_processes = set()

# Current blocklists
current_blocklist = []

# Resource monitoring
last_resource_check = 0
resource_check_interval = 30
system_overloaded = False

# Offline functionality
offline_mode = False
offline_data = {
    'status_updates': [],
    'activity_logs': [],
    'pending_commands': [],
    'last_sync': None
}
OFFLINE_STORAGE_FILE = 'lab_agent_offline_data.json'

# ============================================================================
# NETWORK DISCOVERY
# ============================================================================

def get_local_ip():
    """Get local IP address with enhanced fallback"""
    try:
        # Method 1: Connect to remote address
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('8.8.8.8', 80))
            return s.getsockname()[0]
    except Exception:
        try:
            # Method 2: Hostname resolution
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            try:
                # Method 3: Network interfaces
                interfaces = psutil.net_if_addrs()
                for interface_name, addresses in interfaces.items():
                    for addr in addresses:
                        if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                            return addr.address
            except Exception:
                pass
            return '127.0.0.1'

def get_network_info():
    """Get detailed network information"""
    try:
        interfaces = psutil.net_if_addrs()
        network_info = []
        
        for interface_name, addresses in interfaces.items():
            for addr in addresses:
                if addr.family == socket.AF_INET:
                    network_info.append({
                        'interface': interface_name,
                        'ip': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': getattr(addr, 'broadcast', None)
                    })
        
        return network_info
    except Exception as e:
        pretty_log('ERROR', f'Failed to get network info: {e}', 'NETWORK')
        return []

def discover_backend_server():
    """Enhanced backend server discovery for DHCP environments"""
    pretty_log('INFO', '🔍 Starting automatic backend server discovery...', 'NETWORK')
    
    # Get local IP to determine network range
    local_ip = get_local_ip()
    if local_ip == '127.0.0.1':
        pretty_log('WARNING', 'Could not determine local IP, using fallback discovery', 'NETWORK')
        local_ip = '192.168.1.100'
    
    # Extract network prefix
    ip_parts = local_ip.split('.')
    if len(ip_parts) == 4:
        network_prefix = '.'.join(ip_parts[:3])
    else:
        network_prefix = '192.168.1'
    
    pretty_log('INFO', f'🌐 Scanning network: {network_prefix}.0/24', 'NETWORK')
    
    # Priority IPs to test
    priority_ips = [
        f'{network_prefix}.1',    # Gateway
        f'{network_prefix}.2',    # Common server
        f'{network_prefix}.10',   # Server range start
        f'{network_prefix}.50',   # Server range middle
        f'{network_prefix}.100',  # Server range end
        f'{network_prefix}.254',  # Common server
    ]
    
    # Fallback networks
    fallback_ips = [
        '192.168.1.1', '192.168.1.2', '192.168.1.10', '192.168.1.50', '192.168.1.100',
        '192.168.0.1', '192.168.0.2', '192.168.0.10', '192.168.0.50', '192.168.0.100',
        '10.0.0.1', '10.0.0.2', '10.0.0.10', '10.0.0.50', '10.0.0.100',
        '172.16.0.1', '172.16.0.2', '172.16.0.10', '172.16.0.50', '172.16.0.100',
    ]
    
    # Combine and remove duplicates
    all_ips = list(set(priority_ips + fallback_ips))
    if local_ip in all_ips:
        all_ips.remove(local_ip)
    
    # Test each IP
    for ip in all_ips:
        for port in CONFIG.get('BACKEND_DISCOVERY_PORTS', [4000, 3000, 5000, 8080]):
            backend_url = f'http://{ip}:{port}/api'
            
            try:
                pretty_log('INFO', f'🔍 Testing: {backend_url}', 'NETWORK')
                
                response = requests.get(
                    f'{backend_url}/health',
                    timeout=config.get('BACKEND_DISCOVERY_TIMEOUT', 2),
                    headers={'User-Agent': 'LabMonitor-Agent/2.0.0'}
                )
                
                if response.status_code == 200:
                    pretty_log('SUCCESS', f'✅ Backend server found: {backend_url}', 'NETWORK')
                    return backend_url
                    
            except requests.exceptions.RequestException:
                continue
            except Exception as e:
                continue
    
    pretty_log('WARNING', '⚠️ Could not automatically discover backend server', 'NETWORK')
    return None

# ============================================================================
# CONFIGURATION MANAGEMENT
# ============================================================================

def load_config():
    """Load configuration from file with validation"""
    global CONFIG
    
    try:
        # Start with default config
        CONFIG = DEFAULT_CONFIG.copy()
        
        # Try to load from file if exists
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                user_config = json.load(f)
                # Only update existing keys to prevent security issues
                for key, value in user_config.items():
                    if key in CONFIG:
                        CONFIG[key] = value
                    else:
                        pretty_log('WARNING', f'Ignoring unknown config key: {key}')
        
        # Ensure required directories exist
        os.makedirs(CONFIG.get('OFFLINE_DATA_DIR', 'offline_data'), exist_ok=True)
        
        # Set default backend URL if not configured
        if not CONFIG.get('BACKEND_URL'):
            CONFIG['BACKEND_URL'] = 'http://localhost:4000/api'
        
        # Save the validated config back to file
        save_config()
        pretty_log('SUCCESS', f'Configuration loaded from {CONFIG_FILE}')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to load config: {e}. Using defaults')
        CONFIG = DEFAULT_CONFIG.copy()
    
    return CONFIG

def save_config():
    """Save current configuration to file"""
    global CONFIG
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(CONFIG, f, indent=2)
            pretty_log('SUCCESS', f'Configuration saved to {CONFIG_FILE}')
    except Exception as e:
        pretty_log('ERROR', f'Failed to save config: {e}')

# ============================================================================
# SYSTEM MONITORING
# ============================================================================

def check_system_resources():
    """Enhanced system resource monitoring"""
    global system_overloaded, last_resource_check
    
    try:
        current_time = time.time()
        if current_time - last_resource_check < resource_check_interval:
            return
        
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Check thresholds
        max_cpu = config.get('MAX_CPU_PERCENT', 80)
        max_memory = config.get('MAX_MEMORY_PERCENT', 85)
        
        if cpu_percent > max_cpu or memory_percent > max_memory:
            if not system_overloaded:
                pretty_log('WARNING', f'System overloaded: CPU {cpu_percent}%, Memory {memory_percent}%')
                system_overloaded = True
        else:
            if system_overloaded:
                pretty_log('SUCCESS', f'System recovered: CPU {cpu_percent}%, Memory {memory_percent}%')
                system_overloaded = False
        
        last_resource_check = current_time
        
    except Exception as e:
        pretty_log('ERROR', f'Resource check failed: {e}')

def should_throttle_operations():
    """Check if operations should be throttled"""
    return system_overloaded or not config.get('ENABLE_RESOURCE_PROTECTION', True)

# ============================================================================
# BACKEND COMMUNICATION
# ============================================================================

def check_backend_connection():
    """Enhanced backend connection checking with auto-discovery and offline mode"""
    global CONFIG
    
    # Ensure CONFIG is properly initialized
    if not CONFIG:
        CONFIG = load_config()
    
    # Check if we're in offline mode
    if CONFIG.get('OFFLINE_MODE', False):
        pretty_log("INFO", "Offline mode enabled, skipping backend connection check")
        return False
    
    # Check if we have a backend URL to check
    if not CONFIG.get('BACKEND_URL'):
        pretty_log("WARNING", "No backend URL configured")
        return False
    
    # Check if we already have a working connection
    try:
        response = requests.get(f"{CONFIG['BACKEND_URL']}/health", timeout=5)
        if response.status_code == 200 and 'LabMonitor' in response.text:
            return True
    except (requests.RequestException, ValueError) as e:
        pretty_log("DEBUG", f"Backend connection check failed: {e}")
    
    # If auto-discovery is enabled, try to find the backend
    if CONFIG.get('AUTO_DISCOVER_BACKEND', True):  # Default to True if not set
        pretty_log("INFO", "Attempting to discover backend server...")
        backend_url = discover_backend_server()
        if backend_url:
            CONFIG['BACKEND_URL'] = backend_url
            save_config()
            pretty_log("SUCCESS", f"Discovered backend at {backend_url}")
            return True
    
    # If we get here, we couldn't connect to the backend
    pretty_log("WARNING", "Could not connect to backend server")
    return False

def send_activity_log(log_type, message, details=None):
    """Send activity log to backend with offline support"""
    global DEVICE_ID, offline_mode, offline_data, backend_url
    
    try:
        log_data = {
            'deviceId': DEVICE_ID,
            'type': log_type,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'details': details or {}
        }
        
        if offline_mode:
            offline_data['activity_logs'].append(log_data)
            save_offline_data()
            return True
        
        response = requests.post(
            f'{backend_url}/logs',
            json=log_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200 or response.status_code == 201:
            pretty_log('SUCCESS', f'✅ Log sent successfully: {message}')
            return True
        else:
            pretty_log('WARNING', f'Failed to send activity log: {response.status_code}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to send activity log: {e}')
        return False

# ============================================================================
# DEVICE MANAGEMENT
# ============================================================================

def get_system_info():
    """Get comprehensive system information"""
    try:
        return {
            'platform': platform.system(),
            'platformVersion': platform.release(),
            'architecture': platform.machine(),
            'processor': platform.processor(),
            'hostname': socket.gethostname(),
            'localIP': get_local_ip(),
            'pythonVersion': sys.version,
            'agentVersion': '2.0.0'
        }
    except Exception as e:
        pretty_log('ERROR', f'Failed to get system info: {e}')
        return {}

def get_status():
    """Get enhanced system status with comprehensive metrics"""
    try:
        # Basic metrics
        cpu_val = psutil.cpu_percent(interval=1) or 0
        memory = psutil.virtual_memory()
        memory_val = memory.percent if memory else 0
        
        # Disk usage
        disk_usage = 0
        try:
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
        
        # Running processes
        processes = []
        try:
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
        except:
            pass
        
        return {
            'status': 'On',
            'cpu': cpu_val,
            'memory': memory_val,
            'diskUsage': disk_usage,
            'networkStats': network_stats,
            'uptime': uptime,
            'processes': processes[:50],
            'blocklist': current_blocklist,
            'procList': current_proc_list,
            'examMode': globals().get('exam_mode_active', False),
            'offlineMode': offline_mode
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
            'processes': [],
            'examMode': False,
            'offlineMode': offline_mode
        }

def register_device():
    """Register device with backend"""
    global DEVICE_ID, offline_mode, offline_data
    
    try:
        system_info = get_system_info()
        
        device_data = {
            'name': system_info.get('hostname', 'Unknown Device'),
            'platform': system_info.get('platform', 'Unknown'),
            'localIP': system_info.get('localIP', '127.0.0.1'),
            'systemInfo': system_info,
            'status': 'On',
            'lastSeen': datetime.now().isoformat()
        }
        
        if offline_mode:
            # Use cached device ID or generate new one
            if not DEVICE_ID:
                DEVICE_ID = f"offline_{int(time.time())}"
            pretty_log('WARNING', f'Offline mode: Using device ID {DEVICE_ID}')
            return True
        
        response = requests.post(
            f'{backend_url}/devices/register',
            json=device_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            DEVICE_ID = result.get('deviceId')
            pretty_log('SUCCESS', f'Device registered successfully: {DEVICE_ID}')
            return True
        else:
            pretty_log('ERROR', f'Device registration failed: {response.status_code}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Device registration error: {e}')
        return False

def update_status():
    """Update device status with backend"""
    global DEVICE_ID, offline_mode, offline_data
    
    try:
        if not DEVICE_ID:
            pretty_log('WARNING', 'No device ID, skipping status update')
            return False
        
        status_data = {
            'deviceId': DEVICE_ID,
            'status': get_status(),
            'timestamp': datetime.now().isoformat()
        }
        
        if offline_mode:
            offline_data['status_updates'].append(status_data)
            save_offline_data()
            return True
        
        response = requests.post(
            f'{backend_url}/devices/{DEVICE_ID}/status',
            json=status_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            return True
        else:
            pretty_log('WARNING', f'Status update failed: {response.status_code}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Status update error: {e}')
        return False 

# ============================================================================
# COMMAND HANDLING
# ============================================================================

def poll_commands():
    """Poll for commands from backend"""
    global DEVICE_ID, offline_mode
    
    try:
        if not DEVICE_ID or offline_mode:
            return []
        
        response = requests.get(
            f'{backend_url}/devices/{DEVICE_ID}/commands',
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            # Backend returns { commands: [...] }
            if isinstance(data, dict) and 'commands' in data:
                commands = data['commands'] or []
            else:
                commands = data or []
            if isinstance(commands, list) and len(commands) > 0:
                pretty_log('COMMAND', f'Received {len(commands)} commands')
            return commands if isinstance(commands, list) else []
        else:
            return []
            
    except Exception as e:
        pretty_log('ERROR', f'Command polling failed: {e}')
        return []

def complete_command(cmd_id):
    """Mark command as completed"""
    try:
        if not DEVICE_ID or offline_mode:
            return
        
        response = requests.post(
            f'{backend_url}/devices/{DEVICE_ID}/commands/{cmd_id}/complete',
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            pretty_log('SUCCESS', f'Command {cmd_id} marked as completed')
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to complete command: {e}')

# ============================================================================
# SECURITY FEATURES
# ============================================================================

def kill_process(process_name):
    """Kill process by name"""
    try:
        killed_count = 0
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    proc.wait(timeout=3)
                    killed_count += 1
                    pretty_log('SECURITY', f'Killed process: {proc.info["name"]} (PID: {proc.info["pid"]})')
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                continue
        
        if killed_count > 0:
            pretty_log('SUCCESS', f'Killed {killed_count} processes matching "{process_name}"')
            return True
        else:
            pretty_log('WARNING', f'No processes found matching "{process_name}"')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to kill process: {e}')
        return False

def block_process(process_name):
    """Block process from running"""
    try:
        blocked_processes.add(process_name.lower())
        pretty_log('SECURITY', f'Process blocked: {process_name}')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to block process: {e}')
        return False

def unblock_process(process_name):
    """Unblock process"""
    try:
        blocked_processes.discard(process_name.lower())
        pretty_log('SECURITY', f'Process unblocked: {process_name}')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to unblock process: {e}')
        return False

def monitor_blocked_processes():
    """Monitor and kill blocked processes"""
    global IS_RUNNING
    
    while IS_RUNNING:
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name']
                    if proc_name and any(blocked in proc_name.lower() for blocked in blocked_processes):
                        proc.terminate()
                        pretty_log('SECURITY', f'Blocked process killed: {proc_name}')
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            time.sleep(5)
        except Exception as e:
            pretty_log('ERROR', f'Error in monitor_blocked_processes: {str(e)}')
            time.sleep(5)  # Prevent tight loop on error
        except Exception as e:
            pretty_log('ERROR', f'Process monitoring error: {e}')
            time.sleep(10)

# ============================================================================
# EXAM MODE FEATURES
# ============================================================================

def start_exam_mode(params):
    """Start exam mode with enhanced security"""
    global exam_mode_active, exam_settings
    
    try:
        exam_settings = params
        exam_mode_active = True
        
        pretty_log('EXAM', '📝 Starting exam mode with enhanced security')
        
        # Apply security restrictions
        if config.get('ENABLE_PROCESS_BLOCKING', True):
            blocklist = params.get('blocklist', [])
            for process in blocklist:
                block_process(process)
        
        if config.get('ENABLE_WEBSITE_BLOCKING', True):
            websites = params.get('websites', [])
            block_websites(websites)
        
        if config.get('ENABLE_USB_CONTROL', True):
            block_usb_devices()
        
        if config.get('ENABLE_SCREENSHOT_PREVENTION', True):
            prevent_screenshots()
        
        # Additional exam mode restrictions
        disable_task_manager()
        disable_alt_tab()
        disable_right_click()
        
        pretty_log('SUCCESS', '✅ Exam mode activated successfully')
        send_activity_log('exam_mode', 'Exam mode started', exam_settings)
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to start exam mode: {e}')
        return False

def stop_exam_mode(params):
    """Stop exam mode and restore normal operation"""
    global exam_mode_active, exam_settings
    
    try:
        exam_mode_active = False
        exam_settings = {}
        
        pretty_log('EXAM', '📝 Stopping exam mode')
        
        # Restore normal operation
        restore_normal_operation()
        
        pretty_log('SUCCESS', '✅ Exam mode deactivated successfully')
        send_activity_log('exam_mode', 'Exam mode stopped')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to stop exam mode: {e}')
        return False

def block_internet():
    """Block internet access"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['netsh', 'advfirewall', 'set', 'allprofiles', 'state', 'on'], check=True)
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(['sudo', 'pfctl', '-e'], check=True)
        else:  # Linux
            subprocess.run(['sudo', 'iptables', '-A', 'OUTPUT', '-j', 'DROP'], check=True)
        
        pretty_log('SECURITY', '🌐 Internet access blocked')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to block internet: {e}')
        return False

def block_usb_devices():
    """Block USB devices"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['reg', 'add', 'HKLM\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR', '/v', 'Start', '/t', 'REG_DWORD', '/d', '4', '/f'], check=True)
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(['sudo', 'kextunload', '-b', 'com.apple.iokit.IOUSBHostFamily'], check=True)
        else:  # Linux
            subprocess.run(['sudo', 'modprobe', '-r', 'usb_storage'], check=True)
        
        pretty_log('SECURITY', '🔌 USB devices blocked')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to block USB devices: {e}')
        return False

def disable_task_manager():
    """Disable task manager"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', '🔒 Task manager disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable task manager: {e}')
        return False

def disable_alt_tab():
    """Disable Alt+Tab switching"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableAltTab', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', '🔒 Alt+Tab disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable Alt+Tab: {e}')
        return False

def prevent_screenshots():
    """Prevent screenshots"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableScreenshots', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', '📸 Screenshot prevention enabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to prevent screenshots: {e}')
        return False

def disable_right_click():
    """Disable right-click context menu"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Policies\\Microsoft\\Windows\\Explorer', '/v', 'NoViewContextMenu', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        pretty_log('SECURITY', '🔒 Right-click disabled')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to disable right-click: {e}')
        return False

def restore_normal_operation():
    """Restore normal system operation"""
    try:
        if platform.system() == "Windows":
            # Restore task manager
            subprocess.run(['reg', 'delete', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/f'], check=False)
            # Restore Alt+Tab
            subprocess.run(['reg', 'delete', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableAltTab', '/f'], check=False)
            # Restore screenshots
            subprocess.run(['reg', 'delete', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableScreenshots', '/f'], check=False)
            # Restore right-click
            subprocess.run(['reg', 'delete', 'HKCU\\Software\\Policies\\Microsoft\\Windows\\Explorer', '/v', 'NoViewContextMenu', '/f'], check=False)
            # Restore USB
            subprocess.run(['reg', 'add', 'HKLM\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR', '/v', 'Start', '/t', 'REG_DWORD', '/d', '3', '/f'], check=False)
        
        pretty_log('SUCCESS', '✅ Normal operation restored')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to restore normal operation: {e}')
        return False

# ============================================================================
# WEBSITE BLOCKING
# ============================================================================

def block_websites(blocklist):
    """Block websites using hosts file"""
    global current_blocklist
    
    try:
        if not blocklist:
            return True
        
        hosts_file = '/etc/hosts' if platform.system() != "Windows" else r'C:\Windows\System32\drivers\etc\hosts'
        
        with open(hosts_file, 'r') as f:
            content = f.read()
        
        # Add blocked websites
        for website in blocklist:
            if website not in content:
                content += f'\n127.0.0.1 {website}\n127.0.0.1 www.{website}\n'
        
        with open(hosts_file, 'w') as f:
            f.write(content)
        
        # Flush DNS cache
        flush_dns_cache()
        
        current_blocklist = blocklist.copy()
        
        pretty_log('SECURITY', f'🌐 Blocked {len(blocklist)} websites')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to block websites: {e}')
        return False

def unblock_websites():
    """Unblock all websites"""
    global current_blocklist
    
    try:
        hosts_file = '/etc/hosts' if platform.system() != "Windows" else r'C:\Windows\System32\drivers\etc\hosts'
        
        with open(hosts_file, 'r') as f:
            lines = f.readlines()
        
        # Remove blocked websites
        filtered_lines = []
        for line in lines:
            if not any(website in line for website in current_blocklist):
                filtered_lines.append(line)
        
        with open(hosts_file, 'w') as f:
            f.writelines(filtered_lines)
        
        # Flush DNS cache
        flush_dns_cache()
        
        current_blocklist = []
        
        pretty_log('SECURITY', '🌐 All websites unblocked')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to unblock websites: {e}')
        return False

def flush_dns_cache():
    """Flush DNS cache"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['ipconfig', '/flushdns'], check=True)
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(['sudo', 'dscacheutil', '-flushcache'], check=True)
        else:  # Linux
            subprocess.run(['sudo', 'systemctl', 'restart', 'systemd-resolved'], check=True)
        
        pretty_log('SUCCESS', '🔄 DNS cache flushed')
        return True
    except Exception as e:
        pretty_log('ERROR', f'Failed to flush DNS cache: {e}')
        return False

# ============================================================================
# SCREEN VIEWING
# ============================================================================

def take_screenshot():
    """Take screenshot and upload to backend"""
    try:
        # Take screenshot
        screenshot = Image.grab()
        
        # Save to temporary file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'screenshot_{DEVICE_ID}_{timestamp}.jpg'
        filepath = os.path.join(tempfile.gettempdir(), filename)
        
        # Compress and save
        screenshot.save(filepath, 'JPEG', quality=70, optimize=True)
        
        # Upload to backend
        if not offline_mode:
            upload_screenshot_to_backend(filepath, filename)
        
        pretty_log('SUCCESS', f'📸 Screenshot taken: {filename}')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to take screenshot: {e}')
        return False

def upload_screenshot_to_backend(filepath, filename):
    """Upload screenshot to backend"""
    try:
        with open(filepath, 'rb') as f:
            files = {'screenshot': (filename, f, 'image/jpeg')}
            data = {'deviceId': DEVICE_ID, 'timestamp': datetime.now().isoformat()}
            
            response = requests.post(
                f'{backend_url}/devices/{DEVICE_ID}/screenshots',
                files=files,
                data=data,
                timeout=30
            )
        
        if response.status_code == 200:
            pretty_log('SUCCESS', f'📤 Screenshot uploaded: {filename}')
            os.remove(filepath)  # Clean up
            return True
        else:
            pretty_log('WARNING', f'Screenshot upload failed: {response.status_code}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to upload screenshot: {e}')
        return False

def compress_screenshot(image_data, quality=70, max_size=(800, 600)):
    """Compress screenshot for efficient transmission"""
    try:
        # Open image
        img = Image.open(io.BytesIO(image_data))
        
        # Resize if needed
        if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Compress
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        return output.getvalue()
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to compress screenshot: {e}')
        return image_data

def capture_screenshot_for_viewing():
    """Capture screenshot for real-time viewing"""
    try:
        screenshot = Image.grab()
        
        # Compress for transmission
        output = io.BytesIO()
        screenshot.save(output, format='JPEG', quality=50, optimize=True)
        compressed_data = output.getvalue()
        
        return base64.b64encode(compressed_data).decode('utf-8')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to capture screenshot for viewing: {e}')
        return None

def screen_viewing_loop():
    """Real-time screen viewing loop"""
    global screen_viewing_ws
    
    while screen_viewing_active and running:
        try:
            if screen_viewing_ws and screen_viewing_ws.sock and screen_viewing_ws.sock.connected:
                # Capture and send screenshot
                screenshot_data = capture_screenshot_for_viewing()
                if screenshot_data:
                    screen_viewing_ws.send(json.dumps({
                        'type': 'screenshot',
                        'deviceId': DEVICE_ID,
                        'data': screenshot_data,
                        'timestamp': datetime.now().isoformat()
                    }))
            
            time.sleep(screen_viewing_interval / 1000)
            
        except Exception as e:
            pretty_log('ERROR', f'Screen viewing error: {e}')
            time.sleep(5)

def start_screen_viewing(interval=2000):
    """Start real-time screen viewing"""
    global screen_viewing_active, screen_viewing_interval, screen_viewing_thread, screen_viewing_ws
    
    try:
        screen_viewing_interval = interval
        screen_viewing_active = True
        
        # Connect to WebSocket server
        ws_url = backend_url.replace('http', 'ws').replace('/api', '/ws')
        screen_viewing_ws = websocket.WebSocketApp(
            ws_url,
            on_message=lambda ws, msg: None,
            on_error=lambda ws, error: pretty_log('ERROR', f'WebSocket error: {error}'),
            on_close=lambda ws, close_status_code, close_msg: pretty_log('INFO', 'WebSocket connection closed')
        )
        
        # Start WebSocket connection in thread
        ws_thread = threading.Thread(target=screen_viewing_ws.run_forever, daemon=True)
        ws_thread.start()
        
        # Start screen viewing loop
        screen_viewing_thread = threading.Thread(target=screen_viewing_loop, daemon=True)
        screen_viewing_thread.start()
        
        pretty_log('SUCCESS', f'📺 Screen viewing started (interval: {interval}ms)')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to start screen viewing: {e}')
        return False

def stop_screen_viewing():
    """Stop real-time screen viewing"""
    global screen_viewing_active, screen_viewing_ws
    
    try:
        screen_viewing_active = False
        
        if screen_viewing_ws:
            screen_viewing_ws.close()
            screen_viewing_ws = None
        
        pretty_log('SUCCESS', '📺 Screen viewing stopped')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to stop screen viewing: {e}')
        return False

# ============================================================================
# BROADCAST MODE FUNCTIONS
# ============================================================================

# Global variables for WebRTC viewer
webrtc_viewer_process = None
webrtc_viewer_thread = None

def start_broadcast_mode(params):
    """Start broadcast mode - display admin screen using WebRTC"""
    global broadcast_mode_active, webrtc_viewer_process, webrtc_viewer_thread
    
    try:
        # Extract parameters
        broadcast_id = params.get('broadcast_id', '')
        if not broadcast_id:
            return False, "No broadcast ID provided"
            
        pretty_log("INFO", f"Starting WebRTC viewer for broadcast: {broadcast_id}", "📡")
        
        # Lock the device
        lock_device()
        
        # Start WebRTC viewer in a separate process
        def run_webrtc_viewer():
            try:
                server_url = f"ws://{config['BACKEND_URL'].replace('http://', '').replace('https://', '').split(':')[0]}:4000"
                cmd = [
                    sys.executable,  # Current Python interpreter
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'webrtc_viewer.py'),
                    '--server', server_url,
                    '--broadcast-id', broadcast_id
                ]
                
                # Start the process
                webrtc_viewer_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                
                # Log output
                for line in webrtc_viewer_process.stdout:
                    pretty_log("WEBRTC", line.strip(), "📺")
                    
                # Check for errors
                return_code = webrtc_viewer_process.wait()
                if return_code != 0:
                    error = webrtc_viewer_process.stderr.read()
                    pretty_log("ERROR", f"WebRTC viewer failed with code {return_code}: {error}", "❌")
                    
            except Exception as e:
                pretty_log("ERROR", f"Error in WebRTC viewer: {e}", "❌")
            finally:
                webrtc_viewer_process = None
        
        # Start WebRTC viewer in a separate thread
        webrtc_viewer_thread = threading.Thread(target=run_webrtc_viewer)
        webrtc_viewer_thread.daemon = True
        webrtc_viewer_thread.start()
        
        broadcast_mode_active = True
        pretty_log("INFO", "WebRTC broadcast mode started", "📺")
        
        return True, "WebRTC broadcast mode started"
        
    except Exception as e:
        pretty_log("ERROR", f"Error starting WebRTC broadcast mode: {e}", "❌")
        stop_broadcast_mode({})  # Clean up on error
        return False, f"Failed to start WebRTC broadcast mode: {e}"

def stop_broadcast_mode(params):
    """Stop WebRTC broadcast mode and restore normal operation"""
    global broadcast_mode_active, webrtc_viewer_process, webrtc_viewer_thread
    
    try:
        broadcast_mode_active = False
        
        # Terminate WebRTC viewer process
        if webrtc_viewer_process:
            try:
                if platform.system() == 'Windows':
                    import ctypes
                    ctypes.windll.kernel32.GenerateConsoleCtrlEvent(1, webrtc_viewer_process.pid)
                else:
                    webrtc_viewer_process.terminate()
                webrtc_viewer_process.wait(timeout=5)
            except Exception as e:
                pretty_log("WARNING", f"Error stopping WebRTC viewer: {e}", "⚠️")
                try:
                    webrtc_viewer_process.kill()
                except:
                    pass
            webrtc_viewer_process = None
        
        # Wait for WebRTC viewer thread to finish
        if webrtc_viewer_thread and webrtc_viewer_thread.is_alive():
            webrtc_viewer_thread.join(timeout=5)
        webrtc_viewer_thread = None
        
        # Unlock the device
        unlock_device()
        
        pretty_log("INFO", "WebRTC broadcast mode stopped", "📺")
        return True, "WebRTC broadcast mode stopped"
        
    except Exception as e:
        pretty_log("ERROR", f"Error stopping WebRTC broadcast mode: {e}", "❌")
        return False, f"Failed to stop WebRTC broadcast mode: {e}"

def handle_broadcast_message(ws, message):
    """Handle incoming broadcast messages"""
    try:
        data = json.loads(message)
        
        if data.get('type') == 'broadcast_screenshot':
            # Display the admin screenshot
            display_admin_screenshot(data.get('data'))
            
    except Exception as e:
        pretty_log('ERROR', f'Error handling broadcast message: {e}')

def broadcast_display_loop():
    """Main loop for displaying broadcast content"""
    global broadcast_mode_active
    
    while broadcast_mode_active:
        try:
            # Keep the loop running to maintain WebSocket connection
            time.sleep(broadcast_interval / 1000)
            
        except Exception as e:
            pretty_log('ERROR', f'Broadcast display loop error: {e}')
            break
    
    pretty_log('INFO', '📺 Broadcast display loop ended')

def display_admin_screenshot(screenshot_data):
    """Display admin screenshot in full screen"""
    try:
        if not screenshot_data:
            return
        
        # Decode base64 screenshot
        image_data = base64.b64decode(screenshot_data)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
            temp_file.write(image_data)
            temp_file_path = temp_file.name
        
        # Display image based on platform
        if platform.system() == "Windows":
            display_screenshot_windows(temp_file_path)
        elif platform.system() == "Darwin":  # macOS
            display_screenshot_macos(temp_file_path)
        else:  # Linux
            display_screenshot_linux(temp_file_path)
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to display admin screenshot: {e}')

def display_screenshot_windows(image_path):
    """Display screenshot on Windows"""
    try:
        # Use Windows Photo Viewer or default image viewer
        subprocess.run(['start', image_path], shell=True, check=True)
    except Exception as e:
        pretty_log('ERROR', f'Windows screenshot display failed: {e}')

def display_screenshot_macos(image_path):
    """Display screenshot on macOS"""
    try:
        # Use Preview app
        subprocess.run(['open', '-a', 'Preview', image_path], check=True)
    except Exception as e:
        pretty_log('ERROR', f'macOS screenshot display failed: {e}')

def display_screenshot_linux(image_path):
    """Display screenshot on Linux"""
    try:
        # Try different image viewers
        viewers = ['eog', 'feh', 'display', 'gpicview']
        for viewer in viewers:
            try:
                subprocess.run([viewer, image_path], check=True)
                break
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        else:
            pretty_log('WARNING', 'No suitable image viewer found on Linux')
    except Exception as e:
        pretty_log('ERROR', f'Linux screenshot display failed: {e}')

def lock_device():
    """Lock device to prevent user interaction"""
    global device_lock_active
    
    try:
        device_lock_active = True
        
        if platform.system() == "Windows":
            lock_device_windows()
        elif platform.system() == "Darwin":  # macOS
            lock_device_macos()
        else:  # Linux
            lock_device_linux()
        
        pretty_log('SUCCESS', '🔒 Device locked for broadcast mode')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to lock device: {e}')

def unlock_device():
    """Unlock device and restore normal operation"""
    global device_lock_active
    
    try:
        device_lock_active = False
        
        if platform.system() == "Windows":
            unlock_device_windows()
        elif platform.system() == "Darwin":  # macOS
            unlock_device_macos()
        else:  # Linux
            unlock_device_linux()
        
        pretty_log('SUCCESS', '🔓 Device unlocked')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to unlock device: {e}')

def lock_device_windows():
    """Lock device on Windows"""
    try:
        # Disable task manager
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        # Disable Alt+Tab
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableAltTab', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
        # Disable Windows key
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableWindowsKey', '/t', 'REG_DWORD', '/d', '1', '/f'], check=True)
        
    except Exception as e:
        pretty_log('ERROR', f'Windows device lock failed: {e}')

def unlock_device_windows():
    """Unlock device on Windows"""
    try:
        # Re-enable task manager
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '0', '/f'], check=True)
        
        # Re-enable Alt+Tab
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableAltTab', '/t', 'REG_DWORD', '/d', '0', '/f'], check=True)
        
        # Re-enable Windows key
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', '/v', 'DisableWindowsKey', '/t', 'REG_DWORD', '/d', '0', '/f'], check=True)
        
    except Exception as e:
        pretty_log('ERROR', f'Windows device unlock failed: {e}')

def lock_device_macos():
    """Lock device on macOS"""
    try:
        # Disable Mission Control
        subprocess.run(['defaults', 'write', 'com.apple.dock', 'mcx-expose-disabled', '-bool', 'true'], check=True)
        
        # Disable Dashboard
        subprocess.run(['defaults', 'write', 'com.apple.dashboard', 'mcx-disabled', '-bool', 'true'], check=True)
        
        # Restart Dock to apply changes
        subprocess.run(['killall', 'Dock'], check=True)
        
    except Exception as e:
        pretty_log('ERROR', f'macOS device lock failed: {e}')

def unlock_device_macos():
    """Unlock device on macOS"""
    try:
        # Re-enable Mission Control
        subprocess.run(['defaults', 'write', 'com.apple.dock', 'mcx-expose-disabled', '-bool', 'false'], check=True)
        
        # Re-enable Dashboard
        subprocess.run(['defaults', 'write', 'com.apple.dashboard', 'mcx-disabled', '-bool', 'false'], check=True)
        
        # Restart Dock to apply changes
        subprocess.run(['killall', 'Dock'], check=True)
        
    except Exception as e:
        pretty_log('ERROR', f'macOS device unlock failed: {e}')

def lock_device_linux():
    """Lock device on Linux"""
    try:
        # Disable Alt+Tab (requires window manager support)
        # This is a simplified approach - in practice, you'd need to interact with the window manager
        pass
        
    except Exception as e:
        pretty_log('ERROR', f'Linux device lock failed: {e}')

def unlock_device_linux():
    """Unlock device on Linux"""
    try:
        # Re-enable Alt+Tab
        pass
        
    except Exception as e:
        pretty_log('ERROR', f'Linux device unlock failed: {e}')

# ============================================================================
# MESSAGE DISPLAY
# ============================================================================

def show_message(message, title="LabMonitor"):
    """Show message to user"""
    try:
        if platform.system() == "Windows":
            subprocess.run(['msg', '*', f'{title}: {message}'], check=True)
        elif platform.system() == "Darwin":  # macOS
            subprocess.run(['osascript', '-e', f'display dialog "{message}" with title "{title}"'], check=True)
        else:  # Linux
            subprocess.run(['notify-send', title, message], check=True)
        
        pretty_log('SUCCESS', f'💬 Message displayed: {message}')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to show message: {e}')
        return False

def send_message_to_screen(message, title="Lab Monitor"):
    """Send message to screen with enhanced display"""
    try:
        # Try multiple methods for better compatibility
        success = False
        
        # Method 1: Native system notification
        try:
            success = show_message(message, title)
        except:
            pass
        
        # Method 2: Python GUI (if available)
        if not success:
            try:
                import tkinter as tk
                from tkinter import messagebox
                
                root = tk.Tk()
                root.withdraw()  # Hide the main window
                messagebox.showinfo(title, message)
                root.destroy()
                success = True
            except:
                pass
        
        # Method 3: Console output
        if not success:
            print(f"\n{'='*50}")
            print(f"{title}")
            print(f"{'='*50}")
            print(f"{message}")
            print(f"{'='*50}\n")
            success = True
        
        if success:
            pretty_log('SUCCESS', f'💬 Message sent: {message}')
            return True
        else:
            pretty_log('WARNING', f'Failed to display message: {message}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to send message: {e}')
        return False

# ============================================================================
# COMMAND EXECUTION
# ============================================================================

def run_command(command):
    """Execute system command"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout.strip()
        error = result.stderr.strip()
        
        if result.returncode == 0:
            pretty_log('SUCCESS', f'Command executed: {command}')
            if output:
                pretty_log('INFO', f'Output: {output}')
            return True
        else:
            pretty_log('WARNING', f'Command failed: {command}')
            if error:
                pretty_log('ERROR', f'Error: {error}')
            return False
            
    except subprocess.TimeoutExpired:
        pretty_log('ERROR', f'Command timed out: {command}')
        return False
    except Exception as e:
        pretty_log('ERROR', f'Command execution error: {e}')
        return False

def handle_command(command):
    """Handle incoming commands"""
    try:
        # Support backend schema { _id, command, params } and agent schema { id, type, params }
        cmd_id = None
        try:
            cmd_id = command.get('_id') or command.get('id')
        except AttributeError:
            # If command is not a dict, ignore
            return False

        cmd_type_raw = command.get('type') or command.get('command')
        cmd_type = (cmd_type_raw or '').lower()
        params = command.get('params', {})
        
        pretty_log('COMMAND', f'Executing command: {cmd_type}')
        
        result = False
        
        if cmd_type == 'ping':
            result = True
        
        elif cmd_type == 'kill_process':
            process_name = params.get('process_name', '')
            result = kill_process(process_name)
        
        elif cmd_type == 'block_process':
            process_name = params.get('process_name', '')
            result = block_process(process_name)
        
        elif cmd_type == 'unblock_process':
            process_name = params.get('process_name', '')
            result = unblock_process(process_name)
        
        elif cmd_type == 'lock_screen':
            result = True  # Implement screen locking
        
        elif cmd_type == 'shutdown_system':
            result = True  # Implement system shutdown
        
        elif cmd_type == 'show_message':
            message = params.get('message', '')
            title = params.get('title', 'LabMonitor')
            result = send_message_to_screen(message, title)
        
        elif cmd_type == 'run_command':
            cmd = params.get('command', '')
            result = run_command(cmd)
        
        elif cmd_type == 'block_websites':
            blocklist = params.get('blocklist', [])
            result = block_websites(blocklist)
            if result:
                flush_dns_cache()
        
        elif cmd_type == 'unblock_websites':
            result = unblock_websites()
            if result:
                flush_dns_cache()
        
        elif cmd_type == 'block_processes':
            proc_list = params.get('proc_list', [])
            message = f'Bulk process blocking: {len(proc_list)} processes'
            pretty_log('COMMAND', message)
            send_activity_log('bulk_command', message, {
                'action': 'block_processes',
                'processes': proc_list,
                'count': len(proc_list)
            })
            global current_proc_list
            current_proc_list = proc_list.copy()
            for process in proc_list:
                block_process(process)
            result = True
        
        elif cmd_type == 'take_screenshot':
            result = take_screenshot()
        
        elif cmd_type == 'start_exam_mode':
            result = start_exam_mode(params)
        
        elif cmd_type == 'stop_exam_mode':
            result = stop_exam_mode(params)
        
        elif cmd_type == 'start_screen_viewing':
            interval = params.get('interval', 2000)
            result = start_screen_viewing(interval)
        
        elif cmd_type == 'stop_screen_viewing':
            result = stop_screen_viewing()
        
        elif cmd_type == 'start_broadcast_mode':
            result = start_broadcast_mode(params)
        
        elif cmd_type == 'stop_broadcast_mode':
            result = stop_broadcast_mode(params)
        
        else:
            pretty_log('WARNING', f'Unknown command type: {cmd_type}')
            result = False
        
        # Mark command as completed
        if cmd_id:
            complete_command(cmd_id)
        
        # Force immediate status update for certain commands
        if cmd_type in ['block_websites', 'unblock_websites', 'block_processes']:
            pretty_log('INFO', 'Forcing immediate status update after command execution')
            update_status()
        
        return result
        
    except Exception as e:
        pretty_log('ERROR', f'Command handling error: {e}')
        return False

# ============================================================================
# OFFLINE FUNCTIONALITY
# ============================================================================

def save_offline_data():
    """Save offline data to file"""
    global offline_data
    
    try:
        offline_data['last_sync'] = datetime.now().isoformat()
        with open(OFFLINE_STORAGE_FILE, 'w') as f:
            json.dump(offline_data, f, indent=2)
    except Exception as e:
        pretty_log('ERROR', f'Failed to save offline data: {e}')

def load_offline_data():
    """Load offline data from file"""
    global offline_data
    
    try:
        if os.path.exists(OFFLINE_STORAGE_FILE):
            with open(OFFLINE_STORAGE_FILE, 'r') as f:
                data = json.load(f)
                offline_data.update(data)
                pretty_log('SUCCESS', 'Offline data loaded')
    except Exception as e:
        pretty_log('ERROR', f'Failed to load offline data: {e}')

def sync_offline_data():
    """Sync offline data with backend"""
    global offline_data, DEVICE_ID, backend_url
    
    try:
        if not offline_data['status_updates'] and not offline_data['activity_logs']:
            return
        
        pretty_log('INFO', '🔄 Syncing offline data with backend')
        
        # Sync status updates
        for status_update in offline_data['status_updates']:
            try:
                response = requests.post(
                    f'{backend_url}/devices/{DEVICE_ID}/status',
                    json=status_update,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                if response.status_code == 200:
                    offline_data['status_updates'].remove(status_update)
            except:
                pass
        
        # Sync activity logs
        for log_entry in offline_data['activity_logs']:
            try:
                response = requests.post(
                    f'{backend_url}/logs',
                    json=log_entry,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                if response.status_code == 200:
                    offline_data['activity_logs'].remove(log_entry)
            except:
                pass
        
        save_offline_data()
        pretty_log('SUCCESS', '✅ Offline data synced')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to sync offline data: {e}')

# ============================================================================
# SIGNAL HANDLING
# ============================================================================

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    global IS_RUNNING
    pretty_log('INFO', '🛑 Shutdown signal received, cleaning up...')
    IS_RUNNING = False

# MAIN EXECUTION
# ============================================================================

def main():
    """Main function with error handling and startup"""
    global CONFIG, DEVICE_ID, IS_RUNNING
    
    # Initialize configuration
    CONFIG = load_config()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Set up logging
    setup_logging()
    
    # Get system info
    system_info = get_system_info()
    DEVICE_ID = system_info['device_id']
    
    pretty_log("INFO", f"Starting LabMonitor Agent on {system_info['hostname']}")
    
    # Check if already running
    if is_already_running():
        pretty_log("ERROR", "Another instance is already running")
        sys.exit(1)
    
    # Register device with backend
    if not register_device():
        pretty_log("WARNING", "Running in offline mode - backend not available")
        CONFIG['OFFLINE_MODE'] = True
    
    # Main execution loop
    IS_RUNNING = True
    last_status_update = 0
    last_heartbeat = 0
    
    try:
        while IS_RUNNING:
            current_time = time.time()
            
            # Update status at regular intervals
            if current_time - last_status_update >= CONFIG['REPORT_INTERVAL']:
                update_status()
                last_status_update = current_time
            
            # Send heartbeat
            if current_time - last_heartbeat >= CONFIG['HEARTBEAT_INTERVAL']:
                send_heartbeat()
                last_heartbeat = current_time
            
            # Poll for commands
            poll_commands()
            
            # Sync offline data if needed
            if CONFIG['OFFLINE_MODE']:
                sync_offline_data()
            
            time.sleep(1)  # Prevent high CPU usage
            
    except KeyboardInterrupt:
        pretty_log("INFO", "Shutting down...")
    except Exception as e:
        pretty_log("ERROR", f"Error: {str(e)}")
    finally:
        cleanup()
        pretty_log("INFO", "Agent stopped")

# ============================================================================
# CORE FUNCTIONS
# ============================================================================

def setup_logging():
    """Set up logging with fallback to stderr if file logging fails"""
    log_level = getattr(logging, CONFIG.get('LOG_LEVEL', 'INFO').upper(), logging.INFO)
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure basic logging to stderr
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[logging.StreamHandler()]
    )
    
    # Try to add file handler with fallback to system temp dir if needed
    try:
        log_file = os.path.join(tempfile.gettempdir(), 'labmonitor_agent.log')
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(log_format))
        logging.getLogger().addHandler(file_handler)
        pretty_log('INFO', f'Logging to file: {log_file}')
    except Exception as e:
        pretty_log('WARNING', f'Could not set up file logging: {e}. Using console logging only.')
    if CONFIG.get('OFFLINE_MODE', False):
        pretty_log("INFO", "Running in offline mode as configured")
        OFFLINE_MODE = True
    else:
        # Try to connect to backend
        if check_backend_connection():
            OFFLINE_MODE = False
            # Register device with backend
            if not register_device():
                pretty_log("ERROR", "Failed to register device with backend")
                sys.exit(1)
        else:
            pretty_log("WARNING", "Could not connect to backend. Running in offline mode.")
            OFFLINE_MODE = True
            
            # Try to load offline data
            if os.path.exists(CONFIG.get('OFFLINE_DATA_DIR', 'offline_data')):
                load_offline_data()
    
    # Start network discovery service
    if NetworkDiscovery is not None:
        try:
            # Only advertise if we're a server or in offline mode
            port = int(CONFIG['BACKEND_URL'].split(':')[-1].rstrip('/api')) if not OFFLINE_MODE else None
            
            discovery = NetworkDiscovery(
                service_name=f"labmonitor-{platform.node()}",
                port=port,
                properties={
                    'type': 'labmonitor',
                    'version': '2.0.0',
                    'hostname': platform.node(),
                    'os': f"{platform.system()} {platform.release()}",
                    'offline': str(OFFLINE_MODE).lower()
                }
            )
            discovery.start()
            
            # Store discovery instance for cleanup
            globals()['_network_discovery'] = discovery
            
            pretty_log("INFO", "Network discovery service started")
        except Exception as e:
            pretty_log("ERROR", f"Failed to start network discovery: {e}")
    else:
        pretty_log("WARNING", "Network discovery module not available")
        
    try:
        # Start process monitoring thread
        threading.Thread(target=monitor_blocked_processes, daemon=True).start()
        
        # Main loop
        RUNNING = True
        last_status_update = 0
        last_command_poll = 0
        
        pretty_log("INFO", "Agent started successfully")
        
        while RUNNING:
            current_time = time.time()
            
            # Update status at regular intervals
            if current_time - last_status_update >= CONFIG['REPORT_INTERVAL']:
                try:
                    update_status()
                    last_status_update = current_time
                except Exception as e:
                    pretty_log("ERROR", f"Error updating status: {e}")
            
            # Poll for commands at a higher frequency
            if current_time - last_command_poll >= CONFIG['COMMAND_POLL_INTERVAL']:
                try:
                    if not OFFLINE_MODE or CONFIG.get('OFFLINE_COMMAND_POLLING', False):
                        poll_commands()
                    last_command_poll = current_time
                except Exception as e:
                    pretty_log("ERROR", f"Error polling commands: {e}")
            
            # Sync offline data if we're back online
            if not OFFLINE_MODE and os.path.exists(CONFIG.get('OFFLINE_DATA_DIR', 'offline_data')):
                try:
                    sync_offline_data()
                except Exception as e:
                    pretty_log("ERROR", f"Error syncing offline data: {e}")
            
            # Small sleep to prevent high CPU usage
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        pretty_log("INFO", "Shutting down gracefully...")
    except Exception as e:
        pretty_log("CRITICAL", f"Fatal error: {e}", exc_info=True)
    finally:
        # Cleanup
        RUNNING = False
        
        # Stop any running services
        if 'screen_viewing_thread' in globals() and screen_viewing_thread.is_alive():
            stop_screen_viewing()
        
        # Stop network discovery
        if '_network_discovery' in globals():
            try:
                _network_discovery.stop()
                pretty_log("INFO", "Network discovery stopped")
            except Exception as e:
                pretty_log("ERROR", f"Error stopping network discovery: {e}")
        
        # Save any pending data
        if OFFLINE_MODE:
            try:
                save_offline_data()
                pretty_log("INFO", "Offline data saved")
            except Exception as e:
                pretty_log("ERROR", f"Error saving offline data: {e}")
        
        pretty_log("INFO", "Agent stopped")

if __name__ == '__main__':
    main() 