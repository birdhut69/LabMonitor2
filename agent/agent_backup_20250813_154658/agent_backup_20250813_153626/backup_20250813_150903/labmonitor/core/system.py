"""
System monitoring and management for LabMonitor agent.
"""

import os
import sys
import time
import platform
import psutil
import socket
import uuid
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from ..utils.logging import pretty_log

@dataclass
class SystemInfo:
    """System information container."""
    hostname: str
    os_name: str
    os_version: str
    architecture: str
    processor: str
    boot_time: float
    device_id: str
    python_version: str
    cpu_cores: int
    total_memory: int  # in bytes
    disks: List[Dict[str, Any]] = field(default_factory=list)
    network_interfaces: List[Dict[str, Any]] = field(default_factory=list)

class SystemMonitor:
    """System monitoring and management."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize system monitor."""
        self.config = config
        self.last_cpu_times = psutil.cpu_times_percent()
        self.last_net_io = psutil.net_io_counters()
        self.last_disk_io = psutil.disk_io_counters()
        self.last_check_time = time.time()
    
    def get_system_info(self) -> SystemInfo:
        """Get comprehensive system information."""
        try:
            # Get basic system info
            hostname = socket.gethostname()
            os_info = platform.uname()
            
            # Generate a unique device ID if not exists
            device_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{hostname}-{os_info.node}"))
            
            # Get disk information
            disks = []
            for part in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    disks.append({
                        'device': part.device,
                        'mountpoint': part.mountpoint,
                        'fstype': part.fstype,
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': usage.percent
                    })
                except Exception as e:
                    pretty_log('WARNING', f'Failed to get disk info for {part.mountpoint}: {e}')
            
            # Get network interfaces
            net_if_addrs = psutil.net_if_addrs()
            net_if_stats = psutil.net_if_stats()
            
            interfaces = []
            for name, addrs in net_if_addrs.items():
                if name == 'lo' or not name:
                    continue
                    
                stats = net_if_stats.get(name, None)
                interface = {
                    'name': name,
                    'is_up': stats.isup if stats else False,
                    'speed': stats.speed if stats else 0,
                    'mtu': stats.mtu if stats else 0,
                    'addresses': []
                }
                
                for addr in addrs:
                    interface['addresses'].append({
                        'family': 'IPv4' if addr.family == socket.AF_INET else 
                                 'IPv6' if addr.family == socket.AF_INET6 else
                                 'MAC' if addr.family == psutil.AF_LINK else 'Other',
                        'address': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': getattr(addr, 'broadcast', ''),
                        'ptp': getattr(addr, 'ptp', '')
                    })
                
                interfaces.append(interface)
            
            return SystemInfo(
                hostname=hostname,
                os_name=os_info.system,
                os_version=os_info.version,
                architecture=os_info.machine,
                processor=os_info.processor,
                boot_time=psutil.boot_time(),
                device_id=device_id,
                python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                cpu_cores=psutil.cpu_count(),
                total_memory=psutil.virtual_memory().total,
                disks=disks,
                network_interfaces=interfaces
            )
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to get system info: {e}')
            # Return minimal system info on error
            return SystemInfo(
                hostname='unknown',
                os_name=sys.platform,
                os_version='unknown',
                architecture='unknown',
                processor='unknown',
                boot_time=time.time(),
                device_id=str(uuid.uuid4()),
                python_version='unknown',
                cpu_cores=1,
                total_memory=0
            )
    
    def get_status(self) -> Dict[str, Any]:
        """Get current system status."""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage (for root partition)
            disk_usage = 0
            try:
                disk_usage = psutil.disk_usage('/').percent
            except:
                try:
                    disk_usage = psutil.disk_usage('C:\\').percent
                except:
                    pass
            
            # Network I/O
            net_io = psutil.net_io_counters()
            time_diff = time.time() - self.last_check_time
            
            net_stats = {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv,
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv,
                'errin': net_io.errin,
                'errout': net_io.errout,
                'dropin': net_io.dropin,
                'dropout': net_io.dropout,
                'bytes_sent_per_sec': (net_io.bytes_sent - self.last_net_io.bytes_sent) / max(time_diff, 0.1),
                'bytes_recv_per_sec': (net_io.bytes_recv - self.last_net_io.bytes_recv) / max(time_diff, 0.1)
            }
            
            # Update last values
            self.last_net_io = net_io
            self.last_check_time = time.time()
            
            # Get process list
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'username': proc.info['username'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_percent': proc.info['memory_percent']
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # Sort by CPU usage
            processes = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:10]
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_used': memory.used,
                'memory_total': memory.total,
                'disk_usage': disk_usage,
                'network': net_stats,
                'processes': processes,
                'uptime': int(time.time() - psutil.boot_time()),
                'online': True
            }
            
        except Exception as e:
            pretty_log('ERROR', f'Failed to get system status: {e}')
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'online': False
            }
    
    def check_system_resources(self) -> Dict[str, Any]:
        """Check system resources against thresholds."""
        status = self.get_status()
        alerts = []
        
        # Check CPU usage
        cpu_threshold = self.config.get('MAX_CPU_USAGE', 80)
        if status['cpu_percent'] > cpu_threshold:
            alerts.append({
                'type': 'high_cpu',
                'message': f'CPU usage is high: {status["cpu_percent"]:.1f}%',
                'value': status['cpu_percent'],
                'threshold': cpu_threshold
            })
        
        # Check memory usage
        memory_threshold = self.config.get('MAX_MEMORY_USAGE', 85)
        if status['memory_percent'] > memory_threshold:
            alerts.append({
                'type': 'high_memory',
                'message': f'Memory usage is high: {status["memory_percent"]:.1f}%',
                'value': status['memory_percent'],
                'threshold': memory_threshold
            })
        
        # Check disk usage
        disk_threshold = self.config.get('MAX_DISK_USAGE', 90)
        if status.get('disk_usage', 0) > disk_threshold:
            alerts.append({
                'type': 'high_disk',
                'message': f'Disk usage is high: {status["disk_usage"]:.1f}%',
                'value': status['disk_usage'],
                'threshold': disk_threshold
            })
        
        return {
            'status': 'warning' if alerts else 'ok',
            'alerts': alerts,
            'metrics': {
                'cpu_percent': status['cpu_percent'],
                'memory_percent': status['memory_percent'],
                'disk_usage': status.get('disk_usage', 0),
                'network': status.get('network', {})
            }
        }

def get_system_info() -> Dict[str, Any]:
    """Get system information (compatibility function)."""
    monitor = SystemMonitor({})
    return monitor.get_system_info().__dict__

def get_status() -> Dict[str, Any]:
    """Get system status (compatibility function)."""
    monitor = SystemMonitor({})
    return monitor.get_status()

def check_system_resources() -> Dict[str, Any]:
    """Check system resources (compatibility function)."""
    monitor = SystemMonitor({})
    return monitor.check_system_resources()
