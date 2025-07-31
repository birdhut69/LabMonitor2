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
from datetime import datetime
import requests
import psutil
import websocket
import base64
import io
from PIL import Image

# Configuration
CONFIG_FILE = 'lab_agent_config.json'
DEFAULT_CONFIG = {
    'BACKEND_URL': 'http://127.0.0.1:4000/api',
    'LAB_NAME': 'Computer Lab',
    'REPORT_INTERVAL': 30,
    'COMMAND_POLL_INTERVAL': 5,
    'LOG_LEVEL': 'INFO',
    'RETRY_ATTEMPTS': 3,
    'RETRY_DELAY': 2,
    'AUTO_START': True,
    'UPDATE_CHECK': True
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
agent_config = DEFAULT_CONFIG.copy()

# Screen viewing variables
screen_viewing_active = False
screen_viewing_interval = 2000  # Default 2 seconds
screen_viewing_thread = None
screen_viewing_ws = None

# Current blocklist and process list for status updates
current_blocklist = []
current_proc_list = []

# Offline functionality
offline_mode = False
offline_data = {
    'status_updates': [],
    'activity_logs': [],
    'pending_commands': [],
    'last_sync': None
}
OFFLINE_STORAGE_FILE = 'lab_agent_offline_data.json'

def pretty_log(level, message, icon=None):
    """Enhanced pretty logging with colors and icons"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    color = LOG_COLORS.get(level, LOG_COLORS['INFO'])
    icon = icon or LOG_ICONS.get(level, '')
    
    print(f"{color}{icon} [{timestamp}] {level}: {message}{LOG_COLORS['RESET']}")

def send_activity_log(log_type, message, details=None):
    """Send activity log to backend or store offline"""
    global device_id, offline_mode, offline_data
    
    if not device_id:
        print(f"⚠️  Cannot send log - no device ID: {message}")
        return
    
    log_data = {
        'deviceId': device_id,
        'type': log_type,
        'message': message,
        'details': details or {},
        'timestamp': datetime.now().isoformat()
    }
    
    if offline_mode:
        # Store offline
        offline_data['activity_logs'].append(log_data)
        save_offline_data()
        pretty_log('INFO', f'Activity log stored offline: {message}')
    else:
        # Try to send to backend
        try:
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
                # Store offline if failed
                offline_data['activity_logs'].append(log_data)
                save_offline_data()
                
        except Exception as e:
            pretty_log('WARNING', f'Activity log error, storing offline: {e}')
            offline_data['activity_logs'].append(log_data)
            save_offline_data()

def save_offline_data():
    """Save offline data to local file"""
    try:
        with open(OFFLINE_STORAGE_FILE, 'w') as f:
            json.dump(offline_data, f, indent=2)
    except Exception as e:
        pretty_log('ERROR', f'Failed to save offline data: {e}')

def load_offline_data():
    """Load offline data from local file"""
    global offline_data
    try:
        if os.path.exists(OFFLINE_STORAGE_FILE):
            with open(OFFLINE_STORAGE_FILE, 'r') as f:
                offline_data = json.load(f)
            pretty_log('INFO', f'Loaded offline data: {len(offline_data["activity_logs"])} logs, {len(offline_data["status_updates"])} status updates')
    except Exception as e:
        pretty_log('WARNING', f'Failed to load offline data: {e}')

def sync_offline_data():
    """Sync offline data with backend when connection is restored"""
    global offline_data, offline_mode
    
    if not offline_data['activity_logs'] and not offline_data['status_updates']:
        return
    
    try:
        pretty_log('INFO', 'Syncing offline data with backend...')
        
        # Sync activity logs
        for log in offline_data['activity_logs']:
            try:
                response = requests.post(f'{backend_url}/logs', json=log, timeout=10)
                if response.status_code == 201:
                    pretty_log('SUCCESS', f'Synced log: {log["message"]}')
                else:
                    pretty_log('WARNING', f'Failed to sync log: {response.status_code}')
            except Exception as e:
                pretty_log('WARNING', f'Failed to sync log: {e}')
        
        # Sync status updates
        for status in offline_data['status_updates']:
            try:
                response = requests.post(f'{backend_url}/devices/{device_id}/status', json=status, timeout=10)
                if response.status_code == 200:
                    pretty_log('SUCCESS', f'Synced status update')
                else:
                    pretty_log('WARNING', f'Failed to sync status: {response.status_code}')
            except Exception as e:
                pretty_log('WARNING', f'Failed to sync status: {e}')
        
        # Clear synced data
        offline_data['activity_logs'] = []
        offline_data['status_updates'] = []
        offline_data['last_sync'] = datetime.now().isoformat()
        save_offline_data()
        
        pretty_log('SUCCESS', 'Offline data sync completed')
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to sync offline data: {e}')

def check_backend_connection():
    """Check if backend is accessible"""
    global offline_mode
    try:
        response = requests.get(f'{backend_url}/settings/status', timeout=5)
        if response.status_code == 200:
            if offline_mode:
                pretty_log('SUCCESS', 'Backend connection restored')
                offline_mode = False
                sync_offline_data()
            return True
        else:
            offline_mode = True
            return False
    except Exception as e:
        offline_mode = True
        return False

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

def fetch_agent_config():
    """Fetch agent configuration from backend settings"""
    global agent_config
    
    try:
        response = requests.get(f'{backend_url}/settings/agent-config', timeout=10)
        if response.status_code == 200:
            config = response.json()
            old_report_interval = agent_config['REPORT_INTERVAL']
            old_poll_interval = agent_config['COMMAND_POLL_INTERVAL']
            
            agent_config.update({
                'BACKEND_URL': config.get('backendUrl', agent_config['BACKEND_URL']),
                'REPORT_INTERVAL': config.get('reportInterval', agent_config['REPORT_INTERVAL']),
                'COMMAND_POLL_INTERVAL': config.get('commandPollInterval', agent_config['COMMAND_POLL_INTERVAL']),
                'RETRY_ATTEMPTS': config.get('retryAttempts', agent_config['RETRY_ATTEMPTS']),
                'RETRY_DELAY': config.get('retryDelay', agent_config['RETRY_DELAY']),
                'LOG_LEVEL': config.get('logLevel', agent_config['LOG_LEVEL']),
                'AUTO_START': config.get('autoStart', agent_config['AUTO_START']),
                'UPDATE_CHECK': config.get('updateCheck', agent_config['UPDATE_CHECK'])
            })
            
            # Log changes if intervals changed
            if old_report_interval != agent_config['REPORT_INTERVAL']:
                pretty_log('INFO', f'Report interval changed from {old_report_interval}s to {agent_config["REPORT_INTERVAL"]}s')
            if old_poll_interval != agent_config['COMMAND_POLL_INTERVAL']:
                pretty_log('INFO', f'Poll interval changed from {old_poll_interval}s to {agent_config["COMMAND_POLL_INTERVAL"]}s')
            
            pretty_log('SUCCESS', f'Agent configuration updated from backend')
            pretty_log('INFO', f'Current config - Report: {agent_config["REPORT_INTERVAL"]}s, Poll: {agent_config["COMMAND_POLL_INTERVAL"]}s, Retry: {agent_config["RETRY_ATTEMPTS"]}x, Log: {agent_config["LOG_LEVEL"]}')
        else:
            pretty_log('WARNING', f'Failed to fetch agent config: {response.status_code}')
    except Exception as e:
        pretty_log('WARNING', f'Failed to fetch agent config: {e}')
        pretty_log('INFO', 'Using local configuration')

def fetch_security_config():
    """Fetch security configuration from backend settings"""
    global exam_settings
    
    try:
        response = requests.get(f'{backend_url}/settings/security-config', timeout=10)
        if response.status_code == 200:
            config = response.json()
            exam_settings.update(config.get('examModeDefaults', {}))
            pretty_log('SUCCESS', f'Security configuration updated from backend')
            pretty_log('INFO', f'Exam mode defaults: {len(exam_settings)} settings loaded')
        else:
            pretty_log('WARNING', f'Failed to fetch security config: {response.status_code}')
    except Exception as e:
        pretty_log('WARNING', f'Failed to fetch security config: {e}')

def check_notification_thresholds():
    """Check if system metrics exceed notification thresholds"""
    try:
        response = requests.get(f'{backend_url}/settings', timeout=5)
        if response.status_code == 200:
            settings = response.json()
            notifications = settings.get('notifications', {})
            
            if not notifications.get('highCPU') and not notifications.get('highMemory'):
                return
            
            cpu_threshold = notifications.get('cpuThreshold', 80)
            memory_threshold = notifications.get('memoryThreshold', 80)
            
            # Get current metrics
            cpu_usage = psutil.cpu_percent(interval=1)
            memory_usage = psutil.virtual_memory().percent
            
            # Check thresholds
            if notifications.get('highCPU') and cpu_usage > cpu_threshold:
                send_activity_log('warning', f'High CPU usage detected: {cpu_usage:.1f}% (threshold: {cpu_threshold}%)', {
                    'metric': 'cpu',
                    'value': cpu_usage,
                    'threshold': cpu_threshold
                })
            
            if notifications.get('highMemory') and memory_usage > memory_threshold:
                send_activity_log('warning', f'High memory usage detected: {memory_usage:.1f}% (threshold: {memory_threshold}%)', {
                    'metric': 'memory',
                    'value': memory_usage,
                    'threshold': memory_threshold
                })
                
    except Exception as e:
        pretty_log('WARNING', f'Failed to check notification thresholds: {e}')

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
            'processes': processes[:50],  # Limit to 50 processes
            'blocklist': current_blocklist,
            'procList': current_proc_list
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
    global current_blocklist
    try:
        if not blocklist:
            pretty_log('INFO', 'No websites to block')
            current_blocklist = []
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
            # Clean domain name (remove www. if present)
            clean_domain = domain.replace('www.', '')
            new_lines.append(f"127.0.0.1 {clean_domain}\n")
            new_lines.append(f"127.0.0.1 www.{clean_domain}\n")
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
        
        # Update current blocklist
        current_blocklist = blocklist.copy()
        pretty_log('INFO', f'Updated current blocklist: {current_blocklist}')
        
        # Update device blocklist in backend
        try:
            update_data = {'blocklist': blocklist}
            response = requests.put(f'{backend_url}/devices/{device_id}', json=update_data, timeout=5)
            if response.status_code == 200:
                pretty_log('SUCCESS', 'Device blocklist updated in backend')
            else:
                pretty_log('WARNING', f'Failed to update device blocklist in backend: {response.status_code}')
        except Exception as e:
            pretty_log('WARNING', f'Could not update device blocklist in backend: {e}')
        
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

def unblock_websites():
    """Unblock all websites by removing LabMonitor block section from hosts file"""
    global current_blocklist
    try:
        system = platform.system().lower()
        if system == 'windows':
            hosts_path = r'C:\Windows\System32\drivers\etc\hosts'
        elif system in ['darwin', 'linux']:
            hosts_path = '/etc/hosts'
        else:
            pretty_log('WARNING', 'Website unblocking not supported on this OS')
            return False
        
        # Read current hosts file
        with open(hosts_path, 'r') as f:
            lines = f.readlines()
        
        # Remove LabMonitor block section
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
        
        # Write back to hosts file
        try:
            with open(hosts_path, 'w') as f:
                f.writelines(new_lines)
        except PermissionError:
            pretty_log('ERROR', f'Permission denied: cannot write to {hosts_path}. Please run the agent as administrator/root (use sudo).')
            return False
        
        message = 'All websites unblocked'
        pretty_log('SUCCESS', message)
        send_activity_log('command', message, {
            'action': 'unblock_websites',
            'count': 0
        })
        
        # Clear current blocklist
        current_blocklist = []
        pretty_log('INFO', 'Cleared current blocklist')
        
        # Update device blocklist in backend
        try:
            update_data = {'blocklist': []}
            response = requests.put(f'{backend_url}/devices/{device_id}', json=update_data, timeout=5)
            if response.status_code == 200:
                pretty_log('SUCCESS', 'Device blocklist cleared in backend')
            else:
                pretty_log('WARNING', f'Failed to clear device blocklist in backend: {response.status_code}')
        except Exception as e:
            pretty_log('WARNING', f'Could not clear device blocklist in backend: {e}')
        
        flush_dns_cache()
        return True
    except Exception as e:
        error_msg = f'Unblock websites failed: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {
            'action': 'unblock_websites',
            'error': str(e)
        })
        return False

def take_screenshot():
    """Take a screenshot and save it"""
    try:
        import os
        from datetime import datetime
        
        # Create screenshots directory if it doesn't exist
        screenshots_dir = os.path.join(os.path.expanduser('~'), 'LabMonitor', 'screenshots')
        os.makedirs(screenshots_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'screenshot_{device_name}_{timestamp}.png'
        filepath = os.path.join(screenshots_dir, filename)
        
        system = platform.system().lower()
        
        if system == 'windows':
            # Use PIL/Pillow for Windows
            try:
                from PIL import ImageGrab
                screenshot = ImageGrab.grab()
                screenshot.save(filepath)
            except ImportError:
                # Fallback to pyautogui
                import pyautogui
                screenshot = pyautogui.screenshot()
                screenshot.save(filepath)
                
        elif system == 'darwin':
            # macOS - use screencapture
            subprocess.run(['screencapture', '-x', filepath], capture_output=True)
            
        elif system == 'linux':
            # Linux - try different methods
            try:
                # Try import
                import pyautogui
                screenshot = pyautogui.screenshot()
                screenshot.save(filepath)
            except:
                # Fallback to xdg-open or other methods
                subprocess.run(['import', '-window', 'root', filepath], capture_output=True)
        
        message = f'Screenshot saved: {filename}'
        pretty_log('SUCCESS', message)
        send_activity_log('action', message, {
            'action': 'take_screenshot',
            'filename': filename,
            'filepath': filepath
        })
        
        # Try to upload to backend if possible
        try:
            upload_screenshot_to_backend(filepath, filename)
        except Exception as e:
            pretty_log('WARNING', f'Could not upload screenshot to backend: {e}')
        
        return True
        
    except Exception as e:
        error_msg = f'Take screenshot failed: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {
            'action': 'take_screenshot',
            'error': str(e)
        })
        return False

def upload_screenshot_to_backend(filepath, filename):
    """Upload screenshot to backend"""
    try:
        import requests
        from requests_toolbelt import MultipartEncoder
        
        if not os.path.exists(filepath):
            pretty_log('ERROR', f'Screenshot file not found: {filepath}')
            return False
        
        # Create multipart form data
        with open(filepath, 'rb') as f:
            encoder = MultipartEncoder(
                fields={
                    'deviceId': str(device_id),
                    'filename': filename,
                    'screenshot': (filename, f, 'image/png')
                }
            )
            
            response = requests.post(
                f'{backend_url}/devices/{device_id}/upload_screenshot',
                data=encoder,
                headers={'Content-Type': encoder.content_type},
                timeout=30
            )
            
            if response.status_code == 200:
                pretty_log('SUCCESS', f'Screenshot uploaded to backend: {filename}')
                return True
            else:
                pretty_log('WARNING', f'Failed to upload screenshot: {response.status_code}')
                return False
                
    except Exception as e:
        pretty_log('WARNING', f'Upload screenshot error: {e}')
        return False

def send_message_to_screen(message, title="Lab Monitor"):
    """Send a message to the device screen"""
    try:
        system = platform.system().lower()
        
        if system == 'windows':
            # Windows - use tkinter for GUI message
            try:
                import tkinter as tk
                from tkinter import messagebox
                
                root = tk.Tk()
                root.withdraw()  # Hide the main window
                messagebox.showinfo(title, message)
                root.destroy()
                
            except ImportError:
                # Fallback to command line
                subprocess.run(['msg', '*', f'{title}: {message}'], capture_output=True)
                
        elif system == 'darwin':
            # macOS - use osascript
            script = f'''
            display dialog "{message}" with title "{title}" buttons {{"OK"}} default button "OK" with icon note
            '''
            subprocess.run(['osascript', '-e', script], capture_output=True)
            
        elif system == 'linux':
            # Linux - try different methods
            try:
                # Try zenity
                subprocess.run(['zenity', '--info', '--title', title, '--text', message], capture_output=True)
            except:
                try:
                    # Try notify-send
                    subprocess.run(['notify-send', title, message], capture_output=True)
                except:
                    # Fallback to echo
                    print(f"\n{title}: {message}\n")
        
        pretty_log('SUCCESS', f'Message displayed: "{message}"')
        send_activity_log('action', f'Message sent: "{message}"', {
            'action': 'send_message',
            'message': message,
            'title': title
        })
        
        return True
        
    except Exception as e:
        error_msg = f'Send message failed: {e}'
        pretty_log('ERROR', error_msg)
        send_activity_log('error', error_msg, {
            'action': 'send_message',
            'error': str(e)
        })
        return False

def compress_screenshot(image_data, quality=70, max_size=(800, 600)):
    """Compress screenshot for efficient transmission"""
    try:
        # Open image from bytes
        image = Image.open(io.BytesIO(image_data))
        
        # Resize if larger than max_size
        if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Convert to RGB if necessary
        if image.mode in ('RGBA', 'LA', 'P'):
            image = image.convert('RGB')
        
        # Compress to JPEG
        output = io.BytesIO()
        image.save(output, format='JPEG', quality=quality, optimize=True)
        compressed_data = output.getvalue()
        output.close()
        
        return compressed_data
        
    except Exception as e:
        pretty_log('ERROR', f'Screenshot compression failed: {e}')
        return image_data  # Return original if compression fails

def capture_screenshot_for_viewing():
    """Capture screenshot optimized for real-time viewing"""
    try:
        system = platform.system().lower()
        
        if system == 'windows':
            # Use PIL/Pillow for Windows
            try:
                from PIL import ImageGrab
                screenshot = ImageGrab.grab()
            except ImportError:
                # Fallback to pyautogui
                import pyautogui
                screenshot = pyautogui.screenshot()
                
        elif system == 'darwin':
            # macOS - use screencapture to temp file
            temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            temp_file.close()
            
            subprocess.run(['screencapture', '-x', temp_file.name], capture_output=True)
            screenshot = Image.open(temp_file.name)
            os.unlink(temp_file.name)  # Clean up temp file
            
        elif system == 'linux':
            # Linux - try different methods
            try:
                import pyautogui
                screenshot = pyautogui.screenshot()
            except:
                # Fallback to import
                temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                temp_file.close()
                
                subprocess.run(['import', '-window', 'root', temp_file.name], capture_output=True)
                screenshot = Image.open(temp_file.name)
                os.unlink(temp_file.name)
        
        # Convert to bytes
        output = io.BytesIO()
        screenshot.save(output, format='PNG')
        image_data = output.getvalue()
        output.close()
        
        # Compress for transmission
        compressed_data = compress_screenshot(image_data)
        
        return base64.b64encode(compressed_data).decode('utf-8')
        
    except Exception as e:
        pretty_log('ERROR', f'Screenshot capture for viewing failed: {e}')
        return None

def screen_viewing_loop():
    """Main loop for screen viewing"""
    global screen_viewing_active, screen_viewing_ws
    
    pretty_log('INFO', f'Starting screen viewing loop (interval: {screen_viewing_interval}ms)')
    
    while screen_viewing_active and running:
        try:
            if screen_viewing_ws and screen_viewing_ws.sock and screen_viewing_ws.sock.connected:
                # Capture and send screenshot
                screenshot_data = capture_screenshot_for_viewing()
                if screenshot_data:
                    message = {
                        'type': 'screenshot',
                        'data': screenshot_data,
                        'timestamp': int(time.time() * 1000)
                    }
                    screen_viewing_ws.send(json.dumps(message))
                    pretty_log('INFO', 'Screenshot sent via WebSocket')
                else:
                    pretty_log('WARNING', 'Failed to capture screenshot')
            else:
                pretty_log('WARNING', 'WebSocket not connected, stopping screen viewing')
                screen_viewing_active = False
                break
                
        except Exception as e:
            pretty_log('ERROR', f'Screen viewing loop error: {e}')
            screen_viewing_active = False
            break
            
        # Sleep for the specified interval
        time.sleep(screen_viewing_interval / 1000.0)
    
    pretty_log('INFO', 'Screen viewing loop stopped')

def on_websocket_message(ws, message):
    """Handle WebSocket messages"""
    try:
        data = json.loads(message)
        pretty_log('INFO', f'WebSocket message received: {data.get("type", "unknown")}')
        
        if data.get('type') == 'viewing_forced_stop':
            stop_screen_viewing()
            
    except Exception as e:
        pretty_log('ERROR', f'WebSocket message handling error: {e}')

def on_websocket_error(ws, error):
    """Handle WebSocket errors"""
    pretty_log('ERROR', f'WebSocket error: {error}')

def on_websocket_close(ws, close_status_code, close_msg):
    """Handle WebSocket close"""
    pretty_log('INFO', f'WebSocket closed: {close_status_code} - {close_msg}')
    global screen_viewing_active
    screen_viewing_active = False

def start_screen_viewing(interval=2000):
    """Start real-time screen viewing"""
    global screen_viewing_active, screen_viewing_interval, screen_viewing_thread, screen_viewing_ws
    
    if screen_viewing_active:
        pretty_log('WARNING', 'Screen viewing already active')
        return False
    
    try:
        # Generate session token
        import hashlib
        session_token = hashlib.sha256(
            (str(device_id) + 'labmonitor-secret').encode()
        ).hexdigest()
        
        # Connect to WebSocket
        ws_url = f"ws://127.0.0.1:4000/ws?deviceId={device_id}&token={session_token}"
        pretty_log('INFO', f'Connecting to WebSocket: {ws_url}')
        
        screen_viewing_ws = websocket.WebSocketApp(
            ws_url,
            on_message=on_websocket_message,
            on_error=on_websocket_error,
            on_close=on_websocket_close
        )
        
        # Start WebSocket connection in a separate thread
        ws_thread = threading.Thread(target=screen_viewing_ws.run_forever)
        ws_thread.daemon = True
        ws_thread.start()
        
        # Wait for connection
        time.sleep(1)
        
        if screen_viewing_ws.sock and screen_viewing_ws.sock.connected:
            screen_viewing_active = True
            screen_viewing_interval = interval
            
            # Start screenshot loop
            screen_viewing_thread = threading.Thread(target=screen_viewing_loop)
            screen_viewing_thread.daemon = True
            screen_viewing_thread.start()
            
            pretty_log('SUCCESS', f'Screen viewing started (interval: {interval}ms)')
            send_activity_log('action', 'Screen viewing started', {
                'action': 'start_screen_viewing',
                'interval': interval
            })
            
            return True
        else:
            pretty_log('ERROR', 'Failed to connect to WebSocket')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Start screen viewing failed: {e}')
        return False

def stop_screen_viewing():
    """Stop real-time screen viewing"""
    global screen_viewing_active, screen_viewing_ws
    
    if not screen_viewing_active:
        pretty_log('WARNING', 'Screen viewing not active')
        return False
    
    try:
        screen_viewing_active = False
        
        # Close WebSocket connection
        if screen_viewing_ws:
            screen_viewing_ws.close()
            screen_viewing_ws = None
        
        pretty_log('SUCCESS', 'Screen viewing stopped')
        send_activity_log('action', 'Screen viewing stopped', {
            'action': 'stop_screen_viewing'
        })
        
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Stop screen viewing failed: {e}')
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
        
        elif cmd_type == 'unblock_websites':
            result = unblock_websites()
            if result:
                flush_dns_cache()  # Flush DNS cache to apply unblocking immediately
        
        elif cmd_type == 'block_processes':
            proc_list = params.get('proc_list', [])
            message = f'Bulk process blocking: {len(proc_list)} processes'
            pretty_log('COMMAND', message)
            send_activity_log('bulk_command', message, {
                'action': 'block_processes',
                'processes': proc_list,
                'count': len(proc_list)
            })
            # Update current process list
            global current_proc_list
            current_proc_list = proc_list.copy()
            pretty_log('INFO', f'Updated current process list: {current_proc_list}')
            for process in proc_list:
                block_process(process)
            result = True
        
        elif cmd_type == 'take_screenshot':
            result = take_screenshot()
        
        elif cmd_type == 'send_message':
            message = params.get('message', '')
            title = params.get('title', 'Lab Monitor')
            result = send_message_to_screen(message, title)
        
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
        
        elif cmd_type == 'start_screen_viewing':
            interval = params.get('interval', 2000)
            result = start_screen_viewing(interval)
        
        elif cmd_type == 'stop_screen_viewing':
            result = stop_screen_viewing()
        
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
    global CONFIG, running, offline_mode
    
    # Load configuration
    CONFIG = load_config()
    
    # Load offline data
    load_offline_data()
    
    # Check backend connection
    if not check_backend_connection():
        pretty_log('WARNING', 'Backend not accessible, running in offline mode')
        offline_mode = True
    else:
        # Fetch initial configurations from backend
        fetch_agent_config()
        fetch_security_config()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    pretty_log('INFO', 'LabMonitor Agent v1.4.0 starting...')
    pretty_log('INFO', f'System: {platform.system()} {platform.release()}')
    pretty_log('INFO', f'Backend URL: {backend_url}')
    pretty_log('INFO', f'Offline Mode: {offline_mode}')
    pretty_log('INFO', f'Agent Config: Report={agent_config["REPORT_INTERVAL"]}s, Poll={agent_config["COMMAND_POLL_INTERVAL"]}s, Retry={agent_config["RETRY_ATTEMPTS"]}x')
    
    # Register device (will work offline with cached device ID)
    if not register_device():
        pretty_log('ERROR', 'Failed to register device, exiting...')
        sys.exit(1)
    
    # Start process monitoring thread
    threading.Thread(target=monitor_blocked_processes, daemon=True).start()
    
    # Main loop
    last_status_update = 0
    last_command_poll = 0
    config_refresh_time = 0
    threshold_check_time = 0
    connection_check_time = 0
    
    while running:
        try:
            current_time = time.time()
            
            # Check backend connection periodically (every 30 seconds)
            if current_time - connection_check_time >= 30:
                check_backend_connection()
                connection_check_time = current_time
            
            # Refresh configuration periodically (every 5 minutes) - only if online
            if not offline_mode and current_time - config_refresh_time >= 300:
                fetch_agent_config()
                fetch_security_config()
                config_refresh_time = current_time
                pretty_log('INFO', 'Configuration refreshed from backend')
            
            # Check notification thresholds periodically (every 2 minutes)
            if current_time - threshold_check_time >= 120:
                check_notification_thresholds()
                threshold_check_time = current_time
            
            # Update status periodically
            if current_time - last_status_update >= agent_config['REPORT_INTERVAL']:
                if update_status():
                    last_status_update = current_time
                else:
                    pretty_log('WARNING', 'Status update failed, will retry...')
            
            # Poll for commands (only if online)
            if not offline_mode and current_time - last_command_poll >= agent_config['COMMAND_POLL_INTERVAL']:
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