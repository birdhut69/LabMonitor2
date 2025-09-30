"""
Security management for LabMonitor agent.
"""

import os
import sys
import time
import platform
import subprocess
import threading
from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field

import psutil

from ..utils.logging import pretty_log

class SecurityManager:
    """Manages security features like process blocking and monitoring."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize security manager."""
        self.config = config
        self.blocked_processes: Set[str] = set()
        self.allowed_websites: Set[str] = set()
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        
        # Load initial blocked processes from config
        self.blocked_processes.update(
            p.lower() for p in config.get('BLOCKED_PROCESSES', [])
        )
        
        # Load allowed websites from config
        self.allowed_websites.update(
            w.lower() for w in config.get('ALLOWED_WEBSITES', [])
        )
    
    def start_monitoring(self) -> bool:
        """Start monitoring for blocked processes."""
        if self.monitoring:
            return True
            
        try:
            self.monitoring = True
            self.monitor_thread = threading.Thread(
                target=self._monitor_blocked_processes,
                daemon=True
            )
            self.monitor_thread.start()
            pretty_log('INFO', 'Security monitoring started')
            return True
        except Exception as e:
            pretty_log('ERROR', f'Failed to start security monitoring: {e}')
            self.monitoring = False
            return False
    
    def stop_monitoring(self) -> None:
        """Stop monitoring for blocked processes."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
            self.monitor_thread = None
        pretty_log('INFO', 'Security monitoring stopped')
    
    def _monitor_blocked_processes(self) -> None:
        """Monitor and kill blocked processes."""
        while self.monitoring:
            try:
                self._check_processes()
            except Exception as e:
                pretty_log('ERROR', f'Error in process monitor: {e}')
            
            # Check every second
            time.sleep(1)
    
    def _check_processes(self) -> None:
        """Check for and kill blocked processes."""
        if not self.blocked_processes:
            return
            
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cmdline']):
            try:
                # Check process name and command line
                proc_name = proc.info['name'] or ''
                proc_exe = proc.info['exe'] or ''
                proc_cmd = ' '.join(proc.info['cmdline'] or []) or ''
                
                # Check if any blocked process matches
                for blocked in self.blocked_processes:
                    blocked_lower = blocked.lower()
                    if (blocked_lower in proc_name.lower() or 
                        blocked_lower in proc_exe.lower() or 
                        blocked_lower in proc_cmd.lower()):
                        
                        # Kill the process
                        self._kill_process(proc, blocked)
                        break
                        
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
    
    def _kill_process(self, proc: psutil.Process, blocked_name: str) -> None:
        """Kill a process and log the action."""
        try:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except psutil.TimeoutExpired:
                proc.kill()
            
            pretty_log('SECURITY', 
                     f'Terminated blocked process: {blocked_name} (PID: {proc.pid})',
                     icon='🛑')
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to terminate process {proc.pid}: {e}')
    
    def block_process(self, process_name: str) -> bool:
        """Block a process from running."""
        try:
            process_name = process_name.lower()
            self.blocked_processes.add(process_name)
            
            # Update config if needed
            if 'BLOCKED_PROCESSES' in self.config:
                if process_name not in self.config['BLOCKED_PROCESSES']:
                    self.config['BLOCKED_PROCESSES'].append(process_name)
            
            pretty_log('SECURITY', f'Blocked process: {process_name}', icon='🔒')
            return True
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to block process {process_name}: {e}')
            return False
    
    def unblock_process(self, process_name: str) -> bool:
        """Unblock a process."""
        try:
            process_name = process_name.lower()
            if process_name in self.blocked_processes:
                self.blocked_processes.remove(process_name)
                
                # Update config if needed
                if 'BLOCKED_PROCESSES' in self.config:
                    if process_name in self.config['BLOCKED_PROCESSES']:
                        self.config['BLOCKED_PROCESSES'].remove(process_name)
                
                pretty_log('SECURITY', f'Unblocked process: {process_name}', icon='🔓')
                return True
            return False
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to unblock process {process_name}: {e}')
            return False
    
    def get_blocked_processes(self) -> List[str]:
        """Get list of blocked processes."""
        return list(self.blocked_processes)
    
    def block_website(self, url: str) -> bool:
        """Block access to a website."""
        try:
            # Normalize URL
            url = url.lower().replace('http://', '').replace('https://', '').split('/')[0]
            
            if url not in self.allowed_websites:
                self.allowed_websites.discard(url)
                
                # Update /etc/hosts on Unix-like systems
                if platform.system() in ['Linux', 'Darwin']:
                    with open('/etc/hosts', 'a') as f:
                        f.write(f'\n127.0.0.1\t{url}\n')
                        f.write(f'::1\t\t{url}\n')
                # TODO: Implement for Windows
                
                pretty_log('SECURITY', f'Blocked website: {url}', icon='🌐')
                return True
            return False
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to block website {url}: {e}')
            return False
    
    def unblock_website(self, url: str) -> bool:
        """Unblock access to a website."""
        try:
            # Normalize URL
            url = url.lower().replace('http://', '').replace('https://', '').split('/')[0]
            
            if url in self.allowed_websites:
                self.allowed_websites.remove(url)
                
                # Update /etc/hosts on Unix-like systems
                if platform.system() in ['Linux', 'Darwin']:
                    with open('/etc/hosts', 'r') as f:
                        lines = f.readlines()
                    
                    with open('/etc/hosts', 'w') as f:
                        for line in lines:
                            if url not in line:
                                f.write(line)
                # TODO: Implement for Windows
                
                pretty_log('SECURITY', f'Unblocked website: {url}', icon='🌐')
                return True
            return False
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to unblock website {url}: {e}')
            return False
    
    def get_blocked_websites(self) -> List[str]:
        """Get list of blocked websites."""
        return list(self.allowed_websites)

def monitor_blocked_processes() -> None:
    """
    Compatibility function for monitoring blocked processes.
    This is kept for backward compatibility.
    """
    manager = SecurityManager({})
    manager.start_monitoring()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        manager.stop_monitoring()
