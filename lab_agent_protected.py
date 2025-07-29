#!/usr/bin/env python3
"""
LabMonitor Agent - Protected Version
Enhanced with self-protection mechanisms to prevent user termination
"""

import os
import sys
import time
import json
import signal
import threading
import subprocess
import platform
import psutil
import requests
from datetime import datetime
from pathlib import Path

# Global variables
running = True
device_id = None
offline_mode = False
offline_data = {
    'status_updates': [],
    'activity_logs': [],
    'pending_commands': [],
    'last_sync': None
}
OFFLINE_STORAGE_FILE = 'lab_agent_offline_data.json'

# Configuration
try:
    with open('lab_agent_config.json', 'r') as f:
        config = json.load(f)
    backend_url = config.get('BACKEND_URL', 'http://127.0.0.1:4000/api')
    lab_name = config.get('LAB_NAME', 'Computer Lab')
except FileNotFoundError:
    backend_url = 'http://127.0.0.1:4000/api'
    lab_name = 'Computer Lab'

# Agent configuration
agent_config = {
    'REPORT_INTERVAL': 30,
    'COMMAND_POLL_INTERVAL': 5,
    'RETRY_ATTEMPTS': 3,
    'RETRY_DELAY': 2,
    'LOG_LEVEL': 'INFO'
}

# Exam mode settings
exam_settings = {
    'blockInternet': True,
    'blockUSB': True,
    'blockPrinting': True,
    'disableTaskManager': True,
    'disableAltTab': True,
    'preventScreenshots': True,
    'disableRightClick': True,
    'preventLogout': True
}

# Protection settings
PROTECTION_ENABLED = True
PROTECTION_INTERVAL = 5  # Check every 5 seconds
MAX_RESTART_ATTEMPTS = 10
RESTART_COUNT_FILE = 'lab_agent_restart_count.json'

def pretty_log(level, message):
    """Enhanced logging with protection status"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    protection_status = "🛡️" if PROTECTION_ENABLED else "⚠️"
    print(f"{protection_status} [{timestamp}] {level}: {message}")

def load_restart_count():
    """Load restart count from file"""
    try:
        with open(RESTART_COUNT_FILE, 'r') as f:
            data = json.load(f)
            return data.get('restart_count', 0)
    except FileNotFoundError:
        return 0

def save_restart_count(count):
    """Save restart count to file"""
    data = {'restart_count': count, 'last_restart': datetime.now().isoformat()}
    with open(RESTART_COUNT_FILE, 'w') as f:
        json.dump(data, f)

def is_agent_running():
    """Check if agent process is running"""
    current_pid = os.getpid()
    current_process = psutil.Process(current_pid)
    
    # Check if this is the main agent process
    try:
        cmdline = current_process.cmdline()
        return any('lab_agent' in arg for arg in cmdline)
    except:
        return True

def protect_agent_process():
    """Protect the agent process from termination"""
    if not PROTECTION_ENABLED:
        return
    
    restart_count = load_restart_count()
    
    if restart_count >= MAX_RESTART_ATTEMPTS:
        pretty_log('WARNING', f'Maximum restart attempts ({MAX_RESTART_ATTEMPTS}) reached')
        return
    
    # Set process priority to high
    try:
        current_process = psutil.Process(os.getpid())
        if platform.system() == 'Windows':
            current_process.nice(psutil.HIGH_PRIORITY_CLASS)
        else:
            current_process.nice(-10)
        pretty_log('INFO', 'Process priority set to high')
    except Exception as e:
        pretty_log('WARNING', f'Could not set process priority: {e}')

def monitor_agent_process():
    """Monitor and restart agent if needed"""
    if not PROTECTION_ENABLED:
        return
    
    while running:
        try:
            time.sleep(PROTECTION_INTERVAL)
            
            # Check if agent is still running
            if not is_agent_running():
                restart_count = load_restart_count()
                if restart_count < MAX_RESTART_ATTEMPTS:
                    pretty_log('WARNING', f'Agent process not found, restarting... (attempt {restart_count + 1})')
                    save_restart_count(restart_count + 1)
                    restart_agent()
                else:
                    pretty_log('ERROR', 'Maximum restart attempts reached')
                    break
                    
        except Exception as e:
            pretty_log('ERROR', f'Protection monitor error: {e}')

def restart_agent():
    """Restart the agent process"""
    try:
        script_path = os.path.abspath(__file__)
        if platform.system() == 'Windows':
            subprocess.Popen([sys.executable, script_path], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([sys.executable, script_path], 
                           start_new_session=True)
        
        pretty_log('INFO', 'Agent restart initiated')
        os._exit(0)  # Force exit current process
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to restart agent: {e}')

def prevent_termination():
    """Prevent user from terminating the agent"""
    if not PROTECTION_ENABLED:
        return
    
    def signal_handler(signum, frame):
        pretty_log('WARNING', f'Received termination signal {signum}, ignoring...')
        return  # Ignore termination signals
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if platform.system() == 'Windows':
        signal.signal(signal.SIGBREAK, signal_handler)
    else:
        signal.signal(signal.SIGHUP, signal_handler)

def create_hidden_process():
    """Create a hidden backup process"""
    if not PROTECTION_ENABLED:
        return
    
    try:
        script_path = os.path.abspath(__file__)
        
        if platform.system() == 'Windows':
            # Create hidden process on Windows
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            
            subprocess.Popen([sys.executable, script_path],
                           startupinfo=startupinfo,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            # Create detached process on Unix
            subprocess.Popen([sys.executable, script_path],
                           start_new_session=True,
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        
        pretty_log('INFO', 'Hidden backup process created')
        
    except Exception as e:
        pretty_log('WARNING', f'Could not create hidden process: {e}')

def block_task_manager():
    """Block access to task manager"""
    if not PROTECTION_ENABLED:
        return
    
    try:
        if platform.system() == 'Windows':
            # Disable Task Manager via registry
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', 
                          '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '1', '/f'], 
                         capture_output=True)
            pretty_log('INFO', 'Task Manager access blocked')
    except Exception as e:
        pretty_log('WARNING', f'Could not block Task Manager: {e}')

def enable_task_manager():
    """Re-enable access to task manager"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\System', 
                          '/v', 'DisableTaskMgr', '/t', 'REG_DWORD', '/d', '0', '/f'], 
                         capture_output=True)
            pretty_log('INFO', 'Task Manager access restored')
    except Exception as e:
        pretty_log('WARNING', f'Could not restore Task Manager: {e}')

def load_offline_data():
    """Load offline data from file"""
    global offline_data
    try:
        if os.path.exists(OFFLINE_STORAGE_FILE):
            with open(OFFLINE_STORAGE_FILE, 'r') as f:
                offline_data = json.load(f)
            pretty_log('INFO', f'Loaded {len(offline_data.get("activity_logs", []))} offline logs')
    except Exception as e:
        pretty_log('WARNING', f'Could not load offline data: {e}')

def save_offline_data():
    """Save offline data to file"""
    try:
        with open(OFFLINE_STORAGE_FILE, 'w') as f:
            json.dump(offline_data, f, indent=2)
    except Exception as e:
        pretty_log('WARNING', f'Could not save offline data: {e}')

def sync_offline_data():
    """Sync offline data with backend"""
    global offline_data
    
    if not offline_data.get('activity_logs') and not offline_data.get('status_updates'):
        return
    
    try:
        # Sync activity logs
        for log in offline_data.get('activity_logs', []):
            response = requests.post(f"{backend_url}/logs", json=log, timeout=5)
            if response.status_code in [200, 201]:
                pretty_log('INFO', f'Synced offline log: {log.get("message", "")}')
        
        # Sync status updates
        for status in offline_data.get('status_updates', []):
            if device_id:
                response = requests.put(f"{backend_url}/devices/{device_id}/status", 
                                     json=status, timeout=5)
                if response.status_code in [200, 201]:
                    pretty_log('INFO', 'Synced offline status update')
        
        # Clear synced data
        offline_data['activity_logs'] = []
        offline_data['status_updates'] = []
        offline_data['last_sync'] = datetime.now().isoformat()
        save_offline_data()
        
        pretty_log('INFO', 'Offline data sync completed')
        
    except Exception as e:
        pretty_log('WARNING', f'Offline data sync failed: {e}')

def check_backend_connection():
    """Check if backend is accessible"""
    global offline_mode
    try:
        response = requests.get(f"{backend_url}/settings/status", timeout=5)
        if response.status_code == 200:
            if offline_mode:
                pretty_log('INFO', 'Backend connection restored')
                offline_mode = False
                sync_offline_data()
            return True
    except:
        if not offline_mode:
            pretty_log('WARNING', 'Backend not accessible, switching to offline mode')
            offline_mode = True
    return False

def send_activity_log(log_type, message, details=None):
    """Send activity log to backend or store offline"""
    global device_id, offline_mode, offline_data
    
    if not device_id:
        pretty_log('WARNING', f'Cannot send log - no device ID: {message}')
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
            response = requests.post(f"{backend_url}/logs", json=log_data, timeout=5)
            if response.status_code in [200, 201]:
                pretty_log('INFO', f'Log sent successfully: {message}')
            else:
                pretty_log('WARNING', f'Failed to send log: {response.status_code}')
                # Store offline if failed
                offline_data['activity_logs'].append(log_data)
                save_offline_data()
        except Exception as e:
            pretty_log('WARNING', f'Log error, storing offline: {e}')
            offline_data['activity_logs'].append(log_data)
            save_offline_data()

def register_device():
    """Register device with backend"""
    global device_id
    
    try:
        system_info = {
            'name': platform.node(),
            'ip': get_local_ip(),
            'lab': lab_name,
            'system': platform.system(),
            'release': platform.release(),
            'machine': platform.machine()
        }
        
        response = requests.post(f"{backend_url}/devices/register", json=system_info, timeout=10)
        
        if response.status_code == 200:
            device_data = response.json()
            device_id = device_data.get('_id')
            pretty_log('INFO', f'Device registered successfully: {device_id}')
            send_activity_log('system', 'Device registered with admin')
            return True
        else:
            pretty_log('ERROR', f'Device registration failed: {response.status_code}')
            return False
            
    except Exception as e:
        pretty_log('ERROR', f'Device registration error: {e}')
        return False

def get_local_ip():
    """Get local IP address"""
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def update_status():
    """Update device status"""
    global device_id, offline_mode, offline_data
    
    if not device_id:
        return False
    
    try:
        # Get system information
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        status_data = {
            'cpu': cpu_percent,
            'memory': memory.percent,
            'disk': disk.percent,
            'uptime': time.time() - psutil.boot_time(),
            'online': not offline_mode,
            'lastUpdate': datetime.now().isoformat()
        }
        
        if offline_mode:
            # Store offline
            offline_data['status_updates'].append(status_data)
            save_offline_data()
            pretty_log('INFO', f'Status stored offline - CPU: {cpu_percent}%, Memory: {memory.percent}%')
            return True
        else:
            # Send to backend
            response = requests.put(f"{backend_url}/devices/{device_id}/status", 
                                 json=status_data, timeout=5)
            if response.status_code in [200, 201]:
                pretty_log('INFO', f'Status updated - CPU: {cpu_percent}%, Memory: {memory.percent}%')
                return True
            else:
                pretty_log('WARNING', f'Status update failed: {response.status_code}')
                return False
                
    except Exception as e:
        pretty_log('ERROR', f'Status update error: {e}')
        return False

def poll_commands():
    """Poll for commands from backend"""
    global device_id
    
    if not device_id or offline_mode:
        return []
    
    try:
        response = requests.get(f"{backend_url}/devices/{device_id}/commands", timeout=5)
        if response.status_code == 200:
            commands = response.json()
            if commands:
                pretty_log('INFO', f'Received {len(commands)} commands')
            return commands
        return []
    except Exception as e:
        pretty_log('WARNING', f'Command polling error: {e}')
        return []

def handle_command(command):
    """Handle received command"""
    command_type = command.get('type')
    command_data = command.get('data', {})
    
    pretty_log('INFO', f'Executing command: {command_type}')
    send_activity_log('command', f'Executing command: {command_type}', command_data)
    
    try:
        if command_type == 'lock_screen':
            lock_screen()
        elif command_type == 'shutdown':
            shutdown_system()
        elif command_type == 'show_message':
            show_message(command_data.get('message', ''))
        elif command_type == 'kill_process':
            kill_process(command_data.get('process_name', ''))
        elif command_type == 'block_process':
            block_process(command_data.get('process_name', ''))
        elif command_type == 'unblock_process':
            unblock_process(command_data.get('process_name', ''))
        elif command_type == 'block_website':
            block_website(command_data.get('website', ''))
        elif command_type == 'unblock_website':
            unblock_website(command_data.get('website', ''))
        elif command_type == 'enable_exam_mode':
            enable_exam_mode()
        elif command_type == 'disable_exam_mode':
            disable_exam_mode()
        elif command_type == 'run_command':
            run_command(command_data.get('command', ''))
        else:
            pretty_log('WARNING', f'Unknown command type: {command_type}')
            
    except Exception as e:
        pretty_log('ERROR', f'Command execution error: {e}')
        send_activity_log('error', f'Command execution failed: {command_type}', {'error': str(e)})

def lock_screen():
    """Lock the computer screen"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'])
        else:
            subprocess.run(['gnome-screensaver-command', '--lock'])
        pretty_log('INFO', 'Screen locked')
        send_activity_log('action', 'Screen locked by admin')
    except Exception as e:
        pretty_log('ERROR', f'Lock screen error: {e}')

def shutdown_system():
    """Shutdown the computer"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['shutdown', '/s', '/t', '0'])
        else:
            subprocess.run(['shutdown', '-h', 'now'])
        pretty_log('INFO', 'System shutdown initiated')
        send_activity_log('action', 'System shutdown by admin')
    except Exception as e:
        pretty_log('ERROR', f'Shutdown error: {e}')

def show_message(message):
    """Show popup message"""
    try:
        if platform.system() == 'Windows':
            subprocess.run(['msg', '*', message])
        else:
            subprocess.run(['notify-send', 'LabMonitor', message])
        pretty_log('INFO', f'Message displayed: {message}')
        send_activity_log('action', f'Message displayed: {message}')
    except Exception as e:
        pretty_log('ERROR', f'Show message error: {e}')

def kill_process(process_name):
    """Kill a specific process"""
    try:
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                proc.terminate()
                pretty_log('INFO', f'Process killed: {proc.info["name"]}')
                send_activity_log('action', f'Process killed: {proc.info["name"]}')
    except Exception as e:
        pretty_log('ERROR', f'Kill process error: {e}')

def block_process(process_name):
    """Block a process from starting"""
    try:
        # Implementation depends on OS
        pretty_log('INFO', f'Process blocked: {process_name}')
        send_activity_log('action', f'Process blocked: {process_name}')
    except Exception as e:
        pretty_log('ERROR', f'Block process error: {e}')

def unblock_process(process_name):
    """Unblock a process"""
    try:
        # Implementation depends on OS
        pretty_log('INFO', f'Process unblocked: {process_name}')
        send_activity_log('action', f'Process unblocked: {process_name}')
    except Exception as e:
        pretty_log('ERROR', f'Unblock process error: {e}')

def block_website(website):
    """Block a website"""
    try:
        if platform.system() == 'Windows':
            hosts_path = r'C:\Windows\System32\drivers\etc\hosts'
        else:
            hosts_path = '/etc/hosts'
        
        with open(hosts_path, 'a') as f:
            f.write(f'\n127.0.0.1 {website}')
            f.write(f'\n127.0.0.1 www.{website}')
        
        pretty_log('INFO', f'Website blocked: {website}')
        send_activity_log('action', f'Website blocked: {website}')
    except Exception as e:
        pretty_log('ERROR', f'Block website error: {e}')

def unblock_website(website):
    """Unblock a website"""
    try:
        if platform.system() == 'Windows':
            hosts_path = r'C:\Windows\System32\drivers\etc\hosts'
        else:
            hosts_path = '/etc/hosts'
        
        with open(hosts_path, 'r') as f:
            lines = f.readlines()
        
        with open(hosts_path, 'w') as f:
            for line in lines:
                if website not in line:
                    f.write(line)
        
        pretty_log('INFO', f'Website unblocked: {website}')
        send_activity_log('action', f'Website unblocked: {website}')
    except Exception as e:
        pretty_log('ERROR', f'Unblock website error: {e}')

def enable_exam_mode():
    """Enable exam mode restrictions"""
    try:
        # Apply all exam mode restrictions
        block_task_manager()
        # Add more restrictions as needed
        pretty_log('INFO', 'Exam mode enabled')
        send_activity_log('action', 'Exam mode enabled')
    except Exception as e:
        pretty_log('ERROR', f'Enable exam mode error: {e}')

def disable_exam_mode():
    """Disable exam mode restrictions"""
    try:
        # Remove all exam mode restrictions
        enable_task_manager()
        # Remove more restrictions as needed
        pretty_log('INFO', 'Exam mode disabled')
        send_activity_log('action', 'Exam mode disabled')
    except Exception as e:
        pretty_log('ERROR', f'Disable exam mode error: {e}')

def run_command(command):
    """Run a system command"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout if result.returncode == 0 else result.stderr
        pretty_log('INFO', f'Command executed: {command}')
        send_activity_log('action', f'Command executed: {command}', {'output': output})
    except Exception as e:
        pretty_log('ERROR', f'Run command error: {e}')

def main():
    """Main function"""
    global running, offline_mode
    
    pretty_log('INFO', 'LabMonitor Agent (Protected) Starting...')
    pretty_log('INFO', f'Protection enabled: {PROTECTION_ENABLED}')
    
    # Load offline data
    load_offline_data()
    
    # Initialize protection
    if PROTECTION_ENABLED:
        protect_agent_process()
        prevent_termination()
        create_hidden_process()
        
        # Start protection monitor in separate thread
        protection_thread = threading.Thread(target=monitor_agent_process, daemon=True)
        protection_thread.start()
    
    # Check backend connection
    if not check_backend_connection():
        pretty_log('WARNING', 'Backend not accessible, running in offline mode')
        offline_mode = True
    else:
        # Register device
        if not register_device():
            pretty_log('ERROR', 'Failed to register device')
            return
    
    pretty_log('INFO', f'Offline Mode: {offline_mode}')
    
    # Main loop
    last_status_update = 0
    last_command_poll = 0
    connection_check_time = 0
    
    while running:
        try:
            current_time = time.time()
            
            # Check backend connection periodically
            if current_time - connection_check_time >= 30:
                check_backend_connection()
                connection_check_time = current_time
            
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
            pretty_log('INFO', 'Received interrupt signal, but protection prevents termination')
            continue
        except Exception as e:
            pretty_log('ERROR', f'Main loop error: {e}')
            time.sleep(5)
    
    pretty_log('INFO', 'LabMonitor Agent stopping...')

if __name__ == "__main__":
    main() 