#!/usr/bin/env python3
"""
LabMonitor Agent - A single-file monitoring agent for lab environments

This script provides comprehensive monitoring of lab computers with both online and offline capabilities.
"""

import os
import sys
import time
import json
import socket
import psutil
import logging
import platform
import threading
import subprocess
from datetime import datetime
from typing import Dict, List, Any, Optional, Set, Union

# Try to import requests, but don't fail if not available
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# ========== Configuration ==========
DEFAULT_CONFIG = {
    # Agent settings
    "AGENT_NAME": "LabMonitor Agent",
    "VERSION": "1.0.0",
    "LOG_LEVEL": "INFO",
    "LOG_FILE": "labmonitor_agent.log",
    "SETTINGS_FILE": "labmonitor_settings.json",
    
    # Backend settings
    "BACKEND_URL": "http://localhost:4000",  # Change to your backend URL
    "OFFLINE_MODE": False,
    "REPORT_INTERVAL": 300,  # 5 minutes
    "COMMAND_POLL_INTERVAL": 60,  # 1 minute
    
    # Monitoring settings
    "MONITOR_CPU": True,
    "MONITOR_MEMORY": True,
    "MONITOR_DISK": True,
    "MONITOR_PROCESSES": True,
    "MONITOR_NETWORK": True,
    
    # Security settings
    "EXAM_MODE": False,
    "BLOCKED_PROCESSES": ["taskmgr.exe", "cmd.exe", "powershell.exe", "regedit.exe"],
    "ALLOWED_WEBSITES": ["example.com"],
    
    # Network settings
    "NETWORK_SCAN_INTERVAL": 300,  # 5 minutes
    "DISCOVERY_ENABLED": True
}

# ========== Logging Setup ==========
class LabMonitorAgent:
    """Main LabMonitor agent class."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None, settings_file: str = "labmonitor_settings.json"):
        """Initialize the LabMonitor Agent.
        
        Args:
            config: Optional configuration dictionary
            settings_file: Path to the settings file
        """
        # Initialize basic attributes first
        self._running = False
        self._threads = []
        
        # Initialize logging early to capture any startup issues
        self._setup_logging()
        self.logger.info("Initializing LabMonitor Agent...")
        
        # Load configuration
        try:
            self.config = {**DEFAULT_CONFIG, **(config or {})}
            self.logger.debug("Configuration loaded successfully")
            
            # Load settings
            self.settings = Settings(settings_file)
            self.logger.info(f"Settings loaded from {settings_file}")
            
            # Log basic system info
            self.logger.info(f"System: {platform.system()} {platform.release()} ({platform.machine()})")
            self.logger.info(f"Python: {platform.python_version()}")
            self.logger.info(f"Agent version: {self.config.get('VERSION', 'unknown')}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}", exc_info=True)
            raise
        
    def _setup_logging(self):
        """Set up logging configuration with fallback to console if file logging fails."""
        log_level = getattr(logging, self.config.get("LOG_LEVEL", "INFO").upper())
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        
        # Create formatter
        formatter = logging.Formatter(log_format)
        
        # Set up root logger
        self.logger = logging.getLogger("labmonitor")
        self.logger.setLevel(log_level)
        
        # Clear any existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Try to add file handler, but don't fail if it doesn't work
        log_file = self.config.get("LOG_FILE", "labmonitor_agent.log")
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            self.logger.debug(f"Logging to file: {os.path.abspath(log_file)}")
        except Exception as e:
            self.logger.warning(f"Failed to set up file logging: {e}. Using console logging only.")
        
        self.logger.debug("Logging initialized")

# ========== Settings Management ==========
class Settings:
    """Manages agent settings with persistence."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize settings with default values."""
        self.config = config or {}
        self.device_id = self._get_device_id()
        self.offline_mode = self.config.get("OFFLINE_MODE", False)
        self.exam_mode_active = self.config.get("EXAM_MODE", False)
        self.blocked_processes = set(self.config.get("BLOCKED_PROCESSES", []))
        self.allowed_websites = set(self.config.get("ALLOWED_WEBSITES", []))
        self.last_sync = 0
    
    @staticmethod
    def _get_device_id() -> str:
        """Generate a unique device ID based on system information."""
        try:
            # Use MAC address if available
            if_addrs = psutil.net_if_addrs()
            for interface, addrs in if_addrs.items():
                if interface == 'lo' or not addrs:
                    continue
                for addr in addrs:
                    if addr.family == psutil.AF_LINK:
                        return addr.address.replace(':', '').lower()
            
            # Fallback to hostname
            return socket.gethostname().lower().replace(' ', '_')
        except Exception:
            return "unknown_device"
    
    def update_from_config(self, config: Dict[str, Any]):
        """Update settings from a config dictionary."""
        self.config.update(config)
        self.offline_mode = self.config.get("OFFLINE_MODE", self.offline_mode)
        self.exam_mode_active = self.config.get("EXAM_MODE", self.exam_mode_active)
        
        # Update sets
        if "BLOCKED_PROCESSES" in config:
            self.blocked_processes = set(config["BLOCKED_PROCESSES"])
        if "ALLOWED_WEBSITES" in config:
            self.allowed_websites = set(config["ALLOWED_WEBSITES"])
    
    @classmethod
    def load(cls, file_path: str) -> 'Settings':
        """Load settings from a JSON file."""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    config = json.load(f)
                return cls(config)
        except Exception as e:
            print(f"Error loading settings: {e}")
        return cls()
    
    def save(self, file_path: str) -> bool:
        """Save settings to a JSON file."""
        try:
            with open(file_path, 'w') as f:
                json.dump({
                    "OFFLINE_MODE": self.offline_mode,
                    "EXAM_MODE": self.exam_mode_active,
                    "BLOCKED_PROCESSES": list(self.blocked_processes),
                    "ALLOWED_WEBSITES": list(self.allowed_websites),
                    "LAST_SYNC": self.last_sync,
                    "DEVICE_ID": self.device_id
                }, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False

# ========== System Monitoring ==========
class SystemMonitor:
    """Monitors system resources and processes."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the system monitor."""
        self.config = config
        self.logger = logging.getLogger("labmonitor.system")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current system status."""
        try:
            # Get CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Get memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Get disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Get running processes
            processes = []
            if self.config.get("MONITOR_PROCESSES", True):
                for proc in psutil.process_iter(['pid', 'name', 'username', 'status']):
                    try:
                        processes.append({
                            'pid': proc.info['pid'],
                            'name': proc.info['name'],
                            'user': proc.info['username'],
                            'status': proc.info['status']
                        })
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            
            return {
                'timestamp': int(time.time()),
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'disk_percent': disk_percent,
                'process_count': len(processes),
                'processes': processes,
                'boot_time': psutil.boot_time(),
                'os': f"{platform.system()} {platform.release()}",
                'hostname': socket.gethostname()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting system status: {e}")
            return {}

# ========== Network Management ==========
class NetworkManager:
    """Manages network operations and monitoring."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the network manager."""
        self.config = config
        self.logger = logging.getLogger("labmonitor.network")
        self.local_ip = self.get_local_ip()
    
    def get_local_ip(self) -> str:
        """Get the local IP address of this machine."""
        try:
            # Try to connect to an external host to determine the best interface
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception as e:
            self.logger.warning(f"Could not determine local IP: {e}")
            try:
                return socket.gethostbyname(socket.gethostname())
            except Exception as e:
                self.logger.error(f"Could not get hostname IP: {e}")
                return "127.0.0.1"
    
    def is_online(self) -> bool:
        """Check if the system has an active internet connection."""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=5)
            return True
        except OSError:
            return False

# ========== Security Management ==========
class SecurityManager:
    """Manages security features like process blocking and website restrictions."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the security manager."""
        self.config = config
        self.logger = logging.getLogger("labmonitor.security")
        self.running = False
        self.thread = None
    
    def start_monitoring(self):
        """Start the security monitoring thread."""
        if self.running:
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        self.logger.info("Security monitoring started")
    
    def stop_monitoring(self):
        """Stop the security monitoring thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        self.logger.info("Security monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop for security checks."""
        while self.running:
            self._check_blocked_processes()
            time.sleep(5)  # Check every 5 seconds
    
    def _check_blocked_processes(self):
        """Check for and terminate blocked processes."""
        if not self.config.get("EXAM_MODE", False):
            return
            
        blocked = set(self.config.get("BLOCKED_PROCESSES", []))
        if not blocked:
            return
            
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                proc_name = proc.info['name'].lower()
                if any(blocked_proc.lower() in proc_name for blocked_proc in blocked):
                    self.logger.warning(f"Terminating blocked process: {proc_name} (PID: {proc.info['pid']})")
                    proc.terminate()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

# ========== Main Agent ==========
class LabMonitorAgent:
    """Main LabMonitor agent class."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None, settings_file: str = "labmonitor_settings.json"):
        """Initialize the LabMonitor Agent.
        
        Args:
            config: Optional configuration dictionary
            settings_file: Path to the settings file
        """
        # Initialize basic attributes first
        self._running = False
        self._threads = []
        
        # Initialize logging early to capture any startup issues
        self._setup_logging()
        self.logger.info("Initializing LabMonitor Agent...")
        
        # Load configuration
        try:
            self.config = {**DEFAULT_CONFIG, **(config or {})}
            self.logger.debug("Configuration loaded successfully")
            
            # Load settings
            self.settings = Settings(settings_file)
            self.logger.info(f"Settings loaded from {settings_file}")
            
            # Log basic system info
            self.logger.info(f"System: {platform.system()} {platform.release()} ({platform.machine()})")
            self.logger.info(f"Python: {platform.python_version()}")
            self.logger.info(f"Agent version: {self.config.get('VERSION', 'unknown')}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}", exc_info=True)
            raise
        
    def _setup_logging(self):
        """Set up logging configuration with fallback to console if file logging fails."""
        log_level = getattr(logging, self.config.get("LOG_LEVEL", "INFO").upper())
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        
        # Create formatter
        formatter = logging.Formatter(log_format)
        
        # Set up root logger
        self.logger = logging.getLogger("labmonitor")
        self.logger.setLevel(log_level)
        
        # Clear any existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Try to add file handler, but don't fail if it doesn't work
        log_file = self.config.get("LOG_FILE", "labmonitor_agent.log")
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            self.logger.debug(f"Logging to file: {os.path.abspath(log_file)}")
        except Exception as e:
            self.logger.warning(f"Failed to set up file logging: {e}. Using console logging only.")
        
        self.logger.debug("Logging initialized")

    def start(self):
        """Start the agent and all monitoring threads."""
        if self._running:
            self.logger.warning("Agent is already running")
            return
            
        try:
            self._running = True
            self.logger.info("=" * 50)
            self.logger.info("Starting LabMonitor Agent...")
            self.logger.info(f"Mode: {'OFFLINE' if self.settings.offline_mode else 'ONLINE'}")
            self.logger.info(f"Exam Mode: {'ENABLED' if self.settings.exam_mode else 'DISABLED'}")
            
            # Log configuration summary
            self.logger.debug("Configuration Summary:")
            for key, value in self.config.items():
                if key not in ["API_KEY"]:  # Skip sensitive info
                    self.logger.debug(f"  {key}: {value}")
            
            # Start system monitoring thread
            system_thread = threading.Thread(
                target=self._monitor_system,
                name="SystemMonitor",
                daemon=True
            )
            system_thread.start()
            self._threads.append(system_thread)
            self.logger.info("System monitoring started")
            
            # Start security monitoring thread if in exam mode
            if self.settings.exam_mode:
                security_thread = threading.Thread(
                    target=self._monitor_security,
                    name="SecurityMonitor",
                    daemon=True
                )
                security_thread.start()
                self._threads.append(security_thread)
                self.logger.info("Security monitoring started (Exam Mode)")
            
            # Start status reporting thread if not in offline mode
            if not self.settings.offline_mode and self.config.get("BACKEND_URL"):
                status_thread = threading.Thread(
                    target=self._report_status_loop,
                    name="StatusReporter",
                    daemon=True
                )
                status_thread.start()
                self._threads.append(status_thread)
                self.logger.info(f"Status reporting to {self.config['BACKEND_URL']}")
            
            self.logger.info("LabMonitor Agent started successfully")
            self.logger.info("=" * 50)
            
            # Keep the main thread alive
            while self._running:
                try:
                    time.sleep(1)
                except KeyboardInterrupt:
                    self.logger.info("Shutdown signal received")
                    self.stop()
                    break
                    
        except Exception as e:
            self.logger.error(f"Failed to start agent: {e}", exc_info=True)
            self.stop()
            raise
        return True
    
    def stop(self):
        """Stop the agent and all monitoring threads."""
        if not self._running:
            return
            
        self.logger.info("Stopping LabMonitor Agent...")
        self.running = False
        
        # Stop security monitoring
        self.security_manager.stop_monitoring()
        
        # Wait for threads to finish
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=5)
        
        self.logger.info("LabMonitor Agent stopped")
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent and system."""
        system_status = self.system_monitor.get_status()
        
        return {
            'system': system_status,
            'security': {
                'exam_mode': self.settings.exam_mode_active,
                'blocked_processes': list(self.settings.blocked_processes),
                'allowed_websites': list(self.settings.allowed_websites)
            },
            'network': {
                'online': self.network_manager.is_online(),
                'backend_connected': not self.settings.offline_mode,
                'ip_address': self.network_manager.local_ip
            }
        }
    
    def _status_reporting_loop(self):
        """Main loop for reporting status to the backend."""
        while self.running:
            try:
                status = self.get_status()
                if not self.settings.offline_mode and self.config.get("BACKEND_URL"):
                    self._report_status_to_backend(status)
            except Exception as e:
                self.logger.error(f"Error in status reporting loop: {e}")
            
            # Sleep for the configured interval
            time.sleep(self.config.get("REPORT_INTERVAL", 300))
    
    def _report_status_to_backend(self, status: Dict[str, Any]) -> bool:
        """Report status to the backend server.
        
        Args:
            status: The status data to report
            
        Returns:
            bool: True if successful, False otherwise
        """
        global REQUESTS_AVAILABLE
        if not REQUESTS_AVAILABLE:
            self.logger.warning("Cannot report status: requests module not available")
            self.settings.offline_mode = True
            return False
            
        if self.settings.offline_mode or not self.config.get("BACKEND_URL"):
            return False
            
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/api/status"
        
        try:
            response = requests.post(
                url,
                json=status,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            self.logger.debug(f"Status reported to {url}, status code: {response.status_code}")
            return response.status_code == 200
        except requests.RequestException as e:
            self.logger.error(f"Failed to report status to backend: {e}")
            self.settings.offline_mode = True  # Switch to offline mode on error
            return False

def main():
    """Main entry point for the LabMonitor agent."""
    import argparse
    global REQUESTS_AVAILABLE
    parser = argparse.ArgumentParser(description="LabMonitor Agent")
    parser.add_argument("-c", "--config", help="Path to configuration file")
    parser.add_argument("--offline", action="store_true", help="Run in offline mode")
    parser.add_argument("--exam-mode", action="store_true", help="Enable exam mode")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], 
                       help="Set the logging level")
    
    args = parser.parse_args()
    
    # Create and start the agent
    agent = LabMonitorAgent(config_path=args.config)
    
    # Apply command line overrides
    if args.offline:
        agent.settings.offline_mode = True
    if args.exam_mode:
        agent.settings.exam_mode_active = True
    if args.log_level:
        agent.logger.setLevel(args.log_level)
    
    try:
        agent.start()
        
        # Keep the main thread alive
        while agent.running:
            time.sleep(1)
            
    except KeyboardInterrupt:
        agent.logger.info("Shutting down...")
    finally:
        agent.stop()

if __name__ == "__main__":
    main()
