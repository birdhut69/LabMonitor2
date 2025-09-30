"""
LabMonitor Agent - Main entry point
"""

import os
import sys
import time
import signal
import json
import threading
import requests
from typing import Dict, Any, Optional, Callable, List, Tuple

# Add the parent directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from labmonitor.config.config import load_config, DEFAULT_CONFIG
from labmonitor.config.settings import Settings
from labmonitor.core import SystemMonitor, NetworkManager, SecurityManager
from labmonitor.utils.logging import setup_logging, pretty_log

class LabMonitorAgent:
    """Main LabMonitor agent class."""
    
    def __init__(self, config_path: str = None):
        """Initialize the agent with configuration."""
        self.config = load_config(config_path) if config_path else DEFAULT_CONFIG.copy()
        
        # Set up logging
        log_file = self.config.get('LOG_FILE', 'labmonitor_agent.log')
        log_level = self.config.get('LOG_LEVEL', 'INFO')
        setup_logging(log_file=log_file, log_level=log_level)
        
        # Initialize settings and managers
        self.settings = Settings()
        self.settings.update_from_config(self.config)
        
        # Load saved settings if they exist
        settings_file = self.config.get('SETTINGS_FILE', 'labmonitor_settings.json')
        saved_settings = Settings.load(settings_file)
        if saved_settings:
            self.settings = saved_settings
            self.settings.update_from_config(self.config)  # Ensure config overrides saved settings
        
        # Initialize managers
        self.system_monitor = SystemMonitor(self.config)
        self.network_manager = NetworkManager(self.config)
        self.security_manager = SecurityManager(self.config)
        
        # State
        self.running = False
        self.threads: List[threading.Thread] = []
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        if hasattr(signal, 'SIGBREAK'):
            signal.signal(signal.SIGBREAK, self._signal_handler)
        
        pretty_log('INFO', 'LabMonitor Agent initialized')
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent and system.
        
        Returns:
            Dict containing system, security, and network status
        """
        system_status = self.system_monitor.get_status()
        
        return {
            'system': system_status,
            'security': {
                'exam_mode': self.settings.exam_mode_active,
                'blocked_processes': list(self.settings.blocked_processes),
                'allowed_websites': list(self.settings.allowed_websites)
            },
            'network': {
                'online': not self.settings.offline_mode,
                'backend_connected': bool(self.config.get('BACKEND_URL')),
                'ip_address': self.network_manager.get_local_ip()
            }
        }
        
    def _report_status_to_backend(self, status: Dict[str, Any]) -> bool:
        """Report status to the backend server.
        
        Args:
            status: The status data to report
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.settings.offline_mode or not self.config.get('BACKEND_URL'):
            return False
            
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/api/status"
        
        try:
            response = requests.post(
                url,
                json=status,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            return response.status_code == 200
        except requests.RequestException as e:
            pretty_log('ERROR', f'Failed to report status to backend: {e}')
            return False
            
    def _fetch_commands(self) -> List[Dict[str, Any]]:
        """Fetch pending commands from the backend server.
        
        Returns:
            List of command dictionaries
        """
        if self.settings.offline_mode or not self.config.get('BACKEND_URL') or not self.settings.device_id:
            return []
            
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/api/commands/{self.settings.device_id}"
        
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return response.json()
        except requests.RequestException as e:
            pretty_log('ERROR', f'Failed to fetch commands: {e}')
            
        return []
        
    def _process_commands(self, commands: List[Dict[str, Any]]) -> None:
        """Process a list of commands from the backend.
        
        Args:
            commands: List of command dictionaries
        """
        for cmd in commands:
            self._process_command(cmd)
    
    def _process_command(self, command: Dict[str, Any]) -> None:
        """Process a single command.
        
        Args:
            command: Command dictionary with 'type' and 'data' keys
        """
        cmd_type = command.get('type')
        data = command.get('data', {})
        
        pretty_log('INFO', f'Processing command: {cmd_type}')
        
        # Handle different command types
        if cmd_type == 'set_exam_mode':
            self._handle_exam_mode_command(data.get('enable', False))
        elif cmd_type == 'block_website':
            self._handle_block_website_command(data.get('url', ''))
        elif cmd_type == 'unblock_website':
            self._handle_unblock_website_command(data.get('url', ''))
        elif cmd_type == 'block_process':
            self._handle_block_process_command(data.get('process_name', ''))
        elif cmd_type == 'unblock_process':
            self._handle_unblock_process_command(data.get('process_name', ''))
    
    def _signal_handler(self, signum, frame):
        """Handle termination signals."""
        pretty_log('INFO', f'Received signal {signum}, shutting down...')
        self.stop()
    
    def start(self) -> bool:
        """Start the agent."""
        if self.running:
            return True
        
        try:
            self.running = True
            
            # Start security monitoring
            if self.config.get('ENABLE_SECURITY', True):
                self.security_manager.start_monitoring()
            
            # Start network discovery if enabled
            if self.config.get('AUTO_DISCOVER_BACKEND', True):
                self._start_backend_discovery()
            
            # Start status reporting
            report_interval = self.config.get('REPORT_INTERVAL', 30)
            self._start_status_reporting(report_interval)
            
            # Start command polling if connected to backend
            if not self.settings.offline_mode:
                poll_interval = self.config.get('COMMAND_POLL_INTERVAL', 5)
                self._start_command_polling(poll_interval)
            
            pretty_log('SUCCESS', 'LabMonitor Agent started')
            return True
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to start agent: {e}')
            self.stop()
            return False
    
    def stop(self) -> None:
        """Stop the agent."""
        if not self.running:
            return
        
        pretty_log('INFO', 'Stopping LabMonitor Agent...')
        self.running = False
        
        # Stop all threads
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=5)
        
        # Stop managers
        self.security_manager.stop_monitoring()
        self.network_manager.stop_discovery()
        
        # Save settings
        self.settings.save()
        
        pretty_log('INFO', 'LabMonitor Agent stopped')
    
    def _start_status_reporting(self, interval: int) -> None:
        """Start the status reporting thread."""
        def report_status():
            while self.running:
                try:
                    status = self.system_monitor.get_status()
                    self._report_status_to_backend(status)
                except Exception as e:
                    pretty_log('ERROR', f'Status reporting error: {e}')
                
                # Sleep for the interval, checking running flag frequently
                for _ in range(interval * 10):
                    if not self.running:
                        break
                    time.sleep(0.1)
        
        thread = threading.Thread(target=report_status, daemon=True, name='StatusReporter')
        thread.start()
        self.threads.append(thread)
    
    def _start_command_polling(self, interval: int) -> None:
        """Start the command polling thread."""
        def poll_commands():
            while self.running:
                try:
                    commands = self._fetch_commands()
                    for cmd in commands:
                        self._process_command(cmd)
                except Exception as e:
                    pretty_log('ERROR', f'Command polling error: {e}')
                
                # Sleep for the interval, checking running flag frequently
                for _ in range(interval * 10):
                    if not self.running:
                        break
                    time.sleep(0.1)
        
        thread = threading.Thread(target=poll_commands, daemon=True, name='CommandPoller')
        thread.start()
        self.threads.append(thread)
    
    def _start_backend_discovery(self) -> None:
        """Start backend server discovery."""
        def discover():
            pretty_log('INFO', 'Starting backend server discovery...')
            success, result = self.network_manager.discover_backend_server()
            
            if success:
                pretty_log('SUCCESS', f'Discovered backend at {result}')
                self.config['BACKEND_URL'] = result
                self.settings.offline_mode = False
            else:
                pretty_log('WARNING', f'Backend discovery failed: {result}')
                self.settings.offline_mode = True
        
        thread = threading.Thread(target=discover, daemon=True, name='BackendDiscoverer')
        thread.start()
        self.threads.append(thread)
    
    def _report_status_to_backend(self, status: Dict[str, Any]) -> None:
        """Report status to the backend server."""
        if self.settings.offline_mode:
            return
        
        try:
            backend_url = self.config.get('BACKEND_URL')
            if not backend_url:
                return
            
            # TODO: Implement actual API call to backend
            pretty_log('DEBUG', f'Reporting status to {backend_url}')
            
        except Exception as e:
            pretty_log('ERROR', f'Error reporting status: {e}')
    
    def _fetch_commands(self) -> List[Dict[str, Any]]:
        """Fetch pending commands from the backend."""
        if self.settings.offline_mode or not self.settings.device_id:
            return []
        
        try:
            # TODO: Implement actual API call to fetch commands
            return []
            
        except Exception as e:
            pretty_log('ERROR', f'Error fetching commands: {e}')
            return []
    
    def _process_command(self, command: Dict[str, Any]) -> None:
        """Process a command from the backend."""
        if not command or 'type' not in command:
            return
        
        command_type = command['type']
        command_data = command.get('data', {})
        
        pretty_log('COMMAND', f'Processing: {command_type}')
        
        try:
            if command_type == 'block_process':
                if name := command_data.get('process_name'):
                    self.security_manager.block_process(name)
            
            elif command_type == 'unblock_process':
                if name := command_data.get('process_name'):
                    self.security_manager.unblock_process(name)
            
            elif command_type == 'block_website':
                if url := command_data.get('url'):
                    self.security_manager.block_website(url)
            
            elif command_type == 'unblock_website':
                if url := command_data.get('url'):
                    self.security_manager.unblock_website(url)
            
            elif command_type == 'enable_exam_mode':
                self.settings.exam_mode_active = True
                pretty_log('EXAM', 'Exam mode enabled')
            
            elif command_type == 'disable_exam_mode':
                self.settings.exam_mode_active = False
                pretty_log('EXAM', 'Exam mode disabled')
            
            else:
                pretty_log('WARNING', f'Unknown command: {command_type}')
        
        except Exception as e:
            pretty_log('ERROR', f'Command {command_type} failed: {e}')

def main():
    """Main entry point for the LabMonitor agent."""
    try:
        # Create and start the agent
        agent = LabMonitorAgent()
        
        if agent.start():
            # Keep the main thread alive
            while agent.running:
                time.sleep(1)
        
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as e:
        pretty_log('CRITICAL', f'Fatal error: {e}')
        return 1

if __name__ == '__main__':
    sys.exit(main())
