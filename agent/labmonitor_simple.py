#!/usr/bin/env python3
"""
LabMonitor Agent - Simple Version

A lightweight monitoring agent that works both online and offline.
"""

import os
import sys
import time
import json
import socket
import psutil
import signal
import logging
import platform
import subprocess
import threading
import urllib.request
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timezone, timedelta
from collections import defaultdict

# Try to import requests, but it's optional
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    import urllib.request

# ========== Configuration ==========
DEFAULT_CONFIG = {
    "AGENT_NAME": "LabMonitor Agent",
    "VERSION": "1.0.0",
    "LOG_LEVEL": "INFO",
    "LOG_FILE": "labmonitor_agent.log",
    "SETTINGS_FILE": "labmonitor_settings.json",
    "BACKEND_URL": "http://192.0.0.2:4000/api",
    "REPORT_INTERVAL": 10,  # Must be < 30s to appear online in dashboard
    "OFFLINE_MODE": False,
    "EXAM_MODE": False,
    "BLOCKED_PROCESSES": ["taskmgr.exe", "cmd.exe", "powershell.exe"],
}

# ========== Logging Setup ==========
def setup_logging(config: Dict[str, Any]) -> logging.Logger:
    """Set up logging with console and optional file output."""
    log_level = getattr(logging, config.get("LOG_LEVEL", "INFO").upper())
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    logger = logging.getLogger("labmonitor")
    logger.setLevel(log_level)
    
    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter(log_format))
    logger.addHandler(console)
    
    # File handler (if configured)
    log_file = config.get("LOG_FILE")
    if log_file:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(logging.Formatter(log_format))
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Failed to set up file logging: {e}")
    
    return logger

# ========== System Monitoring ==========
class SystemMonitor:
    """Monitors system resources."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("labmonitor.system")
        
    def _get_local_ip(self) -> str:
        """Best-effort discovery of a non-loopback IP address."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            try:
                return socket.gethostbyname(socket.gethostname())
            except Exception:
                return "127.0.0.1"
    
    def get_status(self) -> Dict[str, Any]:
        """Get current system status."""
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'hostname': socket.gethostname(),
            'cpu': self._get_cpu_info(),
            'memory': self._get_memory_info(),
            'disks': self._get_disk_info(),
            'process_count': len(psutil.pids()),
            'online': not self.config['OFFLINE_MODE']
        }
    
    def _get_cpu_info(self) -> Dict[str, Any]:
        """Get CPU usage information."""
        try:
            return {
                'percent': psutil.cpu_percent(interval=1),
                'cores': psutil.cpu_count(),
                'load_avg': psutil.getloadavg() if hasattr(psutil, 'getloadavg') else []
            }
        except Exception as e:
            self.logger.error(f"CPU info error: {e}")
            return {'error': str(e)}
    
    def _get_memory_info(self) -> Dict[str, Any]:
        """Get memory usage information."""
        try:
            mem = psutil.virtual_memory()
            return {
                'total': mem.total,
                'available': mem.available,
                'percent': mem.percent,
                'used': mem.used
            }
        except Exception as e:
            self.logger.error(f"Memory info error: {e}")
            return {'error': str(e)}
    
    def _get_disk_info(self) -> Dict[str, Any]:
        """Get disk usage information."""
        try:
            disks: Dict[str, Any] = {}
            for part in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    disks[part.device] = {
                        'mountpoint': part.mountpoint,
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': usage.percent
                    }
                except Exception:
                    continue
            return disks
        except Exception as e:
            self.logger.error(f"Disk info error: {e}")
            return {'error': str(e)}
    
class SecurityMonitor:
    """Monitors and enforces security policies."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger("labmonitor.security")
        self.blocked_processes = set(config.get("BLOCKED_PROCESSES", []))
    
    def check_processes(self) -> List[Dict[str, Any]]:
        """Check for and optionally terminate blocked processes."""
        # Always monitor if there are blocked processes configured, even outside EXAM_MODE
        if not self.config.get("EXAM_MODE") and not self.blocked_processes:
            return []
        
        violations = []
        for proc in psutil.process_iter(['pid', 'name', 'username']):
            try:
                proc_name = proc.info['name'].lower()
                if any(bp.lower() in proc_name for bp in self.blocked_processes):
                    violations.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'action': 'terminated'
                    })
                    # Enforce termination when matched
                    proc.terminate()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return violations

# ========== Main Agent ==========
class LabMonitorAgent:
    """Main agent class that coordinates monitoring and reporting."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the agent with configuration."""
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        self.logger = setup_logging(self.config)
        self.logger.info("=" * 50)
        self.logger.info(f"{self.config['AGENT_NAME']} v{self.config['VERSION']}")
        self.logger.info(f"Python {platform.python_version()} on {platform.system()}")
        
        self.running = False
        self.threads = []
        
        # Initialize components
        self.monitor = SystemMonitor(self.config)
        self.security = SecurityMonitor(self.config)
        
        self.logger.info("Agent initialized")
    
    def start(self):
        """Start monitoring and reporting."""
        if self.running:
            self.logger.warning("Agent is already running")
            return
            
        self.running = True
        self.logger.info("Starting monitoring...")
        
        # Register device with backend
        if not self.config['OFFLINE_MODE']:
            if not self._register_device():
                self.logger.warning("Failed to register device with backend")
                if not self.config['OFFLINE_MODE']:  # Only switch to offline if not already offline
                    self.logger.info("Switching to offline mode")
                    self.config['OFFLINE_MODE'] = True
        
        # Start monitoring thread
        self._start_thread(self._monitor_loop, "MonitorThread")
        
        # Start security monitoring if in exam mode
        if self.config['EXAM_MODE']:
            self._start_thread(self._security_loop, "SecurityThread")
            
        # Start reporting thread
        self._start_thread(self._reporting_loop, "ReportingThread")
        
        # Start command polling if online
        if not self.config['OFFLINE_MODE']:
            self._start_thread(self._commands_loop, "CommandsThread")
        
        self.logger.info("Agent started. Press Ctrl+C to stop.")
        self.logger.info(f"Backend URL: {self.config['BACKEND_URL']}")
        self.logger.info(f"Device ID: {self.config.get('DEVICE_ID', socket.gethostname())}")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("\nShutdown signal received...")
            self.stop()
    
    def stop(self) -> None:
        """Stop all monitoring and clean up."""
        if not self.running:
            return
            
        self.logger.info("Stopping agent...")
        self.running = False
        
        # Wait for threads to finish
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=5)
        
        self.logger.info("Agent stopped")
        self.logger.info("=" * 50)
    
    def _start_thread(self, target, name: str) -> None:
        """Start a daemon thread."""
        thread = threading.Thread(target=target, name=name, daemon=True)
        thread.start()
        self.threads.append(thread)
    
    def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        while self.running:
            try:
                status = self.monitor.get_status()
                self.logger.debug(f"System status: {json.dumps(status, indent=2)}")
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
            
            time.sleep(60)  # Update every minute
    
    def _security_loop(self) -> None:
        """Security monitoring loop."""
        while self.running:
            try:
                violations = self.security.check_processes()
                if violations and self.config['EXAM_MODE']:
                    self.logger.warning(f"Blocked processes: {len(violations)}")
            except Exception as e:
                self.logger.error(f"Security check error: {e}")
            
            time.sleep(5)  # Check every 5 seconds
    
    def _reporting_loop(self) -> None:
        """Reporting loop for sending data to backend."""
        if self.config['OFFLINE_MODE']:
            return
            
        while self.running:
            try:
                status = self.monitor.get_status()
                self._report_status(status)
            except Exception as e:
                self.logger.error(f"Reporting error: {e}")
            
            time.sleep(self.config['REPORT_INTERVAL'])

    def _commands_loop(self) -> None:
        """Poll backend for pending commands and execute them."""
        if self.config['OFFLINE_MODE']:
            return
        while self.running:
            try:
                device_id = self.config.get('DEVICE_ID')
                if not device_id:
                    time.sleep(5)
                    continue
                base = self.config['BACKEND_URL'].rstrip('/')
                cmds_url = f"{base}/devices/{device_id}/commands"
                try:
                    import requests
                    resp = requests.get(cmds_url, timeout=10)
                    if resp.status_code == 200:
                        data = resp.json() or {}
                        for cmd in data.get('commands', []):
                            self._handle_command(cmd)
                    else:
                        self.logger.debug(f"Commands poll failed: {resp.status_code}")
                except ImportError:
                    import urllib.request
                    with urllib.request.urlopen(cmds_url, timeout=10) as r:
                        payload = json.loads(r.read().decode('utf-8'))
                        for cmd in payload.get('commands', []):
                            self._handle_command(cmd)
            except Exception as e:
                self.logger.error(f"Command polling error: {e}")
            time.sleep(5)

    def _handle_command(self, cmd: Dict[str, Any]) -> None:
        """Execute a single command and mark it complete."""
        try:
            cmd_id = cmd.get('_id') or cmd.get('id')
            command = cmd.get('command')
            params = cmd.get('params', {}) or {}
            self.logger.info(f"Executing command: {command} {params}")
            success = True
            
            if command == 'send_message':
                message = params.get('message', 'Message from LabMonitor')
                title = params.get('title', 'LabMonitor')
                success = self._notify(title, message)
            elif command == 'kill_process':
                pname = (params.get('process_name') or '').lower()
                if not pname:
                    success = False
                else:
                    for p in psutil.process_iter(['pid','name']):
                        try:
                            if p.info['name'] and pname in p.info['name'].lower():
                                p.terminate()
                        except Exception:
                            continue
            elif command == 'block_process' or command == 'block_processes':
                # Update blocked list
                if command == 'block_process':
                    proc_name = params.get('process_name')
                    if proc_name:
                        self.security.blocked_processes.add(proc_name)
                else:
                    proc_list = params.get('proc_list') or []
                    for n in proc_list:
                        self.security.blocked_processes.add(n)
            elif command == 'block_websites':
                blocklist = params.get('blocklist') or []
                try:
                    self._apply_website_blocklist(blocklist)
                except Exception as e:
                    self.logger.error(f"block_websites failed: {e}")
                    success = False
            elif command == 'unblock_websites':
                try:
                    self._clear_website_blocklist()
                except Exception as e:
                    self.logger.error(f"unblock_websites failed: {e}")
                    success = False
            elif command == 'take_screenshot':
                success = self._screenshot()
            elif command == 'lock':
                success = self._lock_screen()
            elif command == 'shutdown':
                success = self._shutdown_system()
            elif command == 'start_exam_mode':
                try:
                    settings = (params.get('settings') or {})
                    self.config['EXAM_MODE'] = True
                    # Apply process blocks
                    for app in settings.get('blockApplications', []):
                        self.security.blocked_processes.add(app)
                    # Optional: Lock screens
                    if settings.get('lockScreens'):
                        try:
                            subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"], check=False)
                        except Exception:
                            pass
                except Exception as e:
                    self.logger.error(f"start_exam_mode failed: {e}")
                    success = False
            elif command == 'stop_exam_mode':
                self.config['EXAM_MODE'] = False
            elif command == 'extend_exam_time':
                # No local action needed for timer-only extension; acknowledge
                success = True
            elif command == 'emergency_override':
                # Disable exam mode and clear process blocks
                self.config['EXAM_MODE'] = False
                self.security.blocked_processes.clear()
            elif command == 'unblock_websites' or command == 'block_websites' or command == 'take_screenshot' or command == 'lock' or command == 'shutdown':
                # Placeholders or OS-specific; implement carefully later
                self.logger.info(f"Command '{command}' received (not fully implemented in simple agent)")
                success = True
            else:
                self.logger.warning(f"Unknown command: {command}")
                success = False
            
            # Mark complete
            if cmd_id and self.config.get('DEVICE_ID'):
                base = self.config['BACKEND_URL'].rstrip('/')
                complete_url = f"{base}/devices/{self.config['DEVICE_ID']}/commands/{cmd_id}/complete"
                try:
                    import requests
                    requests.post(complete_url, json={'success': success}, timeout=10)
                except ImportError:
                    import urllib.request
                    req = urllib.request.Request(complete_url, data=json.dumps({'success': success}).encode('utf-8'), headers={'Content-Type':'application/json'}, method='POST')
                    urllib.request.urlopen(req, timeout=10)
        except Exception as e:
            self.logger.error(f"Command handling error: {e}")

    # ========== Cross-platform Utilities ==========
    def _notify(self, title: str, message: str) -> bool:
        try:
            os_name = platform.system()
            if os_name == 'Darwin':
                subprocess.run(["osascript", "-e", f'display notification "{message}" with title "{title}"'], check=False)
                return True
            elif os_name == 'Windows':
                # Use PowerShell toast notification
                ps_cmd = f"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
                ps_cmd += f"$template = [Windows.UI.Notifications.ToastTemplateType]::ToastText02;"
                ps_cmd += f"$xml = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent($template);"
                ps_cmd += f"$xml.GetElementsByTagName('text')[0].AppendChild($xml.CreateTextNode('{title}')) > $null;"
                ps_cmd += f"$xml.GetElementsByTagName('text')[1].AppendChild($xml.CreateTextNode('{message}')) > $null;"
                ps_cmd += f"$toast = [Windows.UI.Notifications.ToastNotification]::new($xml);"
                ps_cmd += f"$notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('LabMonitor');"
                ps_cmd += f"$notifier.Show($toast);"
                subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=False)
                return True
            else:
                # Linux: try notify-send
                subprocess.run(["notify-send", title, message], check=False)
                return True
        except Exception as e:
            self.logger.error(f"notify failed: {e}")
            return False

    def _screenshot(self) -> bool:
        try:
            os_name = platform.system()
            ts = int(time.time())
            if os_name == 'Darwin':
                out = f"/tmp/labmonitor_screenshot_{ts}.png"
                subprocess.run(["screencapture", "-x", out], check=True)
                self.logger.info(f"Screenshot saved: {out}")
                return True
            elif os_name == 'Windows':
                # Use PowerShell .NET to capture screen to temp PNG
                out = os.path.join(os.environ.get('TEMP', 'C:\\Windows\\Temp'), f"labmonitor_screenshot_{ts}.png")
                ps = (
                    "$bmp = New-Object Drawing.Bitmap([System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width,"
                    "[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height);"
                    "$graphics = [System.Drawing.Graphics]::FromImage($bmp);"
                    "$graphics.CopyFromScreen(0,0,0,0,$bmp.Size);"
                    f"$bmp.Save('{out}', [System.Drawing.Imaging.ImageFormat]::Png);"
                )
                subprocess.run(["powershell", "-NoProfile", "-Command",
                                "Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing; " + ps], check=False)
                self.logger.info(f"Screenshot saved: {out}")
                return True
            else:
                # Linux: try gnome-screenshot or import (ImageMagick)
                out = f"/tmp/labmonitor_screenshot_{ts}.png"
                ret = subprocess.run(["gnome-screenshot", "-f", out], check=False)
                if ret.returncode != 0:
                    ret = subprocess.run(["import", "-window", "root", out], check=False)
                ok = ret.returncode == 0
                if ok:
                    self.logger.info(f"Screenshot saved: {out}")
                else:
                    self.logger.error("screenshot failed: no available tool (gnome-screenshot/import)")
                return ok
        except Exception as e:
            self.logger.error(f"screenshot failed: {e}")
            return False

    def _lock_screen(self) -> bool:
        try:
            os_name = platform.system()
            if os_name == 'Darwin':
                subprocess.run(["/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession", "-suspend"], check=False)
                return True
            elif os_name == 'Windows':
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
                return True
            else:
                # Linux
                # Try loginctl, then gnome-screensaver-command, then xdg-screensaver
                if subprocess.run(["loginctl", "lock-session"], check=False).returncode == 0:
                    return True
                if subprocess.run(["gnome-screensaver-command", "-l"], check=False).returncode == 0:
                    return True
                if subprocess.run(["xdg-screensaver", "lock"], check=False).returncode == 0:
                    return True
                self.logger.error("lock_screen failed: no available tool")
                return False
        except Exception as e:
            self.logger.error(f"lock_screen failed: {e}")
            return False

    def _shutdown_system(self) -> bool:
        try:
            os_name = platform.system()
            if os_name == 'Darwin':
                subprocess.Popen(["osascript", "-e", 'tell app "System Events" to shut down'])
                return True
            elif os_name == 'Windows':
                subprocess.run(["shutdown", "/s", "/t", "0"], check=False)
                return True
            else:
                subprocess.run(["systemctl", "poweroff"], check=False)
                return True
        except Exception as e:
            self.logger.error(f"shutdown failed: {e}")
            return False

    # ========== Website Blocking (Cross-platform) ==========
    def _hosts_path(self) -> str:
        os_name = platform.system()
        if os_name == 'Windows':
            return os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'System32', 'drivers', 'etc', 'hosts')
        else:
            return '/etc/hosts'

    def _flush_dns(self) -> None:
        try:
            os_name = platform.system()
            if os_name == 'Darwin':
                subprocess.run(["dscacheutil", "-flushcache"], check=False)
                subprocess.run(["killall", "-HUP", "mDNSResponder"], check=False)
            elif os_name == 'Windows':
                subprocess.run(["ipconfig", "/flushdns"], check=False)
            else:
                # Linux: attempt common resolvers
                if subprocess.run(["systemd-resolve", "--flush-caches"], check=False).returncode != 0:
                    subprocess.run(["resolvectl", "flush-caches"], check=False)
        except Exception:
            pass

    def _apply_website_blocklist(self, domains: List[str]) -> None:
        marker_start = "# LABMONITOR BLOCK START\n"
        marker_end = "# LABMONITOR BLOCK END\n"
        lines = []
        path = self._hosts_path()
        try:
            with open(path, 'r') as f:
                lines = f.readlines()
        except Exception as e:
            raise RuntimeError(f"Failed to read hosts file: {e}")
        new_lines = []
        in_block = False
        for line in lines:
            if line.strip() == marker_start.strip():
                in_block = True
                continue
            if line.strip() == marker_end.strip():
                in_block = False
                continue
            if not in_block:
                new_lines.append(line)
        block = [marker_start]
        for d in domains:
            d = d.strip()
            if not d:
                continue
            block.append(f"127.0.0.1 {d}\n")
            block.append(f"0.0.0.0 {d}\n")
            if not d.startswith('www.'):
                block.append(f"127.0.0.1 www.{d}\n")
                block.append(f"0.0.0.0 www.{d}\n")
        block.append(marker_end)
        new_lines.extend(block)
        try:
            with open(path, 'w') as f:
                f.writelines(new_lines)
            self._flush_dns()
        except Exception as e:
            raise RuntimeError(f"Failed to write hosts file: {e}")

    def _clear_website_blocklist(self) -> None:
        self._apply_website_blocklist([])
    
    def _register_device(self) -> bool:
        """Register device with the backend."""
        if self.config['OFFLINE_MODE']:
            self.logger.warning("Offline mode enabled, skipping device registration")
            return False
            
        # Backend expects POST /api/devices with { name, ip, lab, status }
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/devices"
        ip_addr = self.monitor._get_local_ip() if hasattr(self, 'monitor') else socket.gethostbyname(socket.gethostname())
        device_info = {
            'name': self.config.get('DEVICE_NAME', socket.gethostname()),
            'ip': ip_addr,
            'lab': self.config.get('LAB_NAME', 'default'),
            'status': 'Online'
        }
        
        self.logger.info(f"Attempting to register device with backend: {url}")
        self.logger.debug(f"Device info: {json.dumps(device_info, indent=2)}")
        
        try:
            # First try with requests if available
            try:
                import requests
                response = requests.post(url, json=device_info, timeout=10)
                self.logger.debug(f"Registration response: {response.status_code} - {response.text}")
                
                if response.status_code in [200, 201]:
                    data = response.json()
                    device_id = data.get('_id') or data.get('deviceId')
                    if device_id:
                        self.config['DEVICE_ID'] = device_id
                        self.logger.info(f"Device registered successfully with ID: {device_id}")
                        return True
                    else:
                        self.logger.error("No device ID in registration response")
                        return False
                else:
                    self.logger.error(f"Registration failed: {response.status_code} - {response.text}")
                    return False
                    
            except ImportError:
                # Fallback to urllib if requests is not available
                self.logger.warning("requests module not found, using urllib")
                import urllib.request
                
                req = urllib.request.Request(
                    url,
                    data=json.dumps(device_info).encode('utf-8'),
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                
                with urllib.request.urlopen(req, timeout=10) as response:
                    data = json.loads(response.read().decode('utf-8'))
                    device_id = data.get('_id') or data.get('deviceId')
                    if device_id:
                        self.config['DEVICE_ID'] = device_id
                        self.logger.info(f"Device registered successfully with ID: {device_id}")
                        return True
                    else:
                        self.logger.error("No device ID in registration response")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Device registration failed: {str(e)}", exc_info=True)
            return False
    
    def _report_status(self, status: Dict[str, Any]) -> bool:
        """Report status to backend."""
        if self.config['OFFLINE_MODE']:
            self.logger.debug("Skipping status report (offline mode)")
            return False
            
        device_id = self.config.get('DEVICE_ID')
        if not device_id:
            self.logger.warning("No device ID available, cannot report status")
            return False
            
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/devices/{device_id}/status"
        
        # Add device identification
        status.update({
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'agent_version': self.config.get('VERSION', '1.0.0')
        })
        
        self.logger.info(f"Reporting status to {url}")
        self.logger.debug(f"Status payload: {json.dumps(status, indent=2)}")
        
        try:
            # First try with requests if available
            try:
                import requests
                response = requests.post(url, json=status, timeout=10)
                self.logger.debug(f"Status response: {response.status_code} - {response.text}")
                
                if response.status_code in [200, 201]:
                    self.logger.info("Status reported successfully")
                    return True
                else:
                    self.logger.error(f"Status report failed: {response.status_code} - {response.text}")
                    return False
                    
            except ImportError:
                # Fallback to urllib if requests is not available
                self.logger.warning("requests module not found, using urllib")
                import urllib.request
                
                req = urllib.request.Request(
                    url,
                    data=json.dumps(status).encode('utf-8'),
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                
                with urllib.request.urlopen(req, timeout=10) as response:
                    if response.status in [200, 201]:
                        self.logger.info("Status reported successfully")
                        return True
                    else:
                        self.logger.error(f"Status report failed: {response.status} - {response.reason}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Failed to report status: {str(e)}", exc_info=True)
            self.logger.warning("Switching to offline mode due to connection error")
            self.config['OFFLINE_MODE'] = True
            return False

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="LabMonitor Agent")
    parser.add_argument("--offline", action="store_true", help="Run in offline mode")
    parser.add_argument("--exam", action="store_true", help="Enable exam mode")
    parser.add_argument("--log-level", help="Logging level (DEBUG, INFO, WARNING, ERROR)")
    parser.add_argument("--backend-url", help="Override backend base URL (e.g., http://host:4000/api)")
    args = parser.parse_args()
    
    # Load config from file if present
    config: Dict[str, Any] = {}
    try:
        config_path = os.path.join(os.path.dirname(__file__), 'agent_config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                file_cfg = json.load(f)
                if isinstance(file_cfg, dict):
                    config.update(file_cfg)
    except Exception as e:
        logging.getLogger("labmonitor").warning(f"Failed to load agent_config.json: {e}")
    
    # Environment override for backend URL
    env_backend = os.environ.get('LABMONITOR_BACKEND_URL')
    if env_backend:
        config["BACKEND_URL"] = env_backend
        logging.getLogger("labmonitor").info(f"Using BACKEND_URL from environment: {env_backend}")

    # Apply CLI overrides only when explicitly provided
    if args.offline:
        config["OFFLINE_MODE"] = True
    if args.exam:
        config["EXAM_MODE"] = True
    if args.log_level:
        config["LOG_LEVEL"] = args.log_level
    if args.backend_url:
        config["BACKEND_URL"] = args.backend_url
        logging.getLogger("labmonitor").info(f"Using BACKEND_URL from CLI: {args.backend_url}")
    
    # Start the agent
    agent = LabMonitorAgent(config)
    try:
        agent.start()
    except KeyboardInterrupt:
        agent.stop()
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
