"""
Network management and discovery for LabMonitor agent.
"""

import socket
import time
import ipaddress
import threading
from typing import Dict, List, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field

import requests
import psutil
from zeroconf import Zeroconf, ServiceBrowser, ServiceInfo, IPVersion
from zeroconf.const import _SERVICE_TYPE_ENUMERATION_NAME

from ..utils.logging import pretty_log

@dataclass
class NetworkService:
    """Represents a discovered network service."""
    name: str
    type: str
    address: str
    port: int
    properties: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'type': self.type,
            'address': self.address,
            'port': self.port,
            'properties': self.properties
        }

class NetworkManager:
    """Network management and service discovery."""
    
    SERVICE_TYPE = '_labmonitor._tcp.local.'
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize network manager."""
        self.config = config
        self.zeroconf = None
        self.services = {}
        self.callbacks = []
        self.running = False
    
    def start_discovery(self) -> bool:
        """Start network service discovery."""
        if self.running:
            return True
            
        try:
            self.zeroconf = Zeroconf(ip_version=IPVersion.V4Only)
            self.browser = ServiceBrowser(
                self.zeroconf, 
                self.SERVICE_TYPE, 
                handlers=[self._on_service_state_change]
            )
            self.running = True
            pretty_log('INFO', 'Network discovery started')
            return True
        except Exception as e:
            pretty_log('ERROR', f'Failed to start network discovery: {e}')
            return False
    
    def stop_discovery(self) -> None:
        """Stop network service discovery."""
        if self.zeroconf:
            self.zeroconf.close()
            self.zeroconf = None
        self.running = False
        pretty_log('INFO', 'Network discovery stopped')
    
    def _on_service_state_change(self, zeroconf: Zeroconf, service_type: str, name: str, state_change: str) -> None:
        """Handle service state changes."""
        if state_change == 'Added':
            info = zeroconf.get_service_info(service_type, name)
            if info:
                service = self._create_service_from_info(info, name, service_type)
                self.services[name] = service
                self._notify_callbacks(service, 'added')
                pretty_log('INFO', f'Discovered service: {service.name} at {service.address}:{service.port}')
        
        elif state_change == 'Removed':
            service = self.services.pop(name, None)
            if service:
                self._notify_callbacks(service, 'removed')
                pretty_log('INFO', f'Service removed: {service.name}')
    
    def _create_service_from_info(self, info: ServiceInfo, name: str, service_type: str) -> NetworkService:
        """Create a NetworkService from ServiceInfo."""
        address = info.parsed_addresses[0] if info.parsed_addresses else info.address
        
        # Convert properties from bytes to strings
        properties = {
            key.decode() if isinstance(key, bytes) else key: 
            value[0].decode() if isinstance(value, list) and value and isinstance(value[0], bytes)
            else value.decode() if isinstance(value, bytes)
            else value
            for key, value in (info.properties or {}).items()
        }
        
        return NetworkService(
            name=name,
            type=service_type,
            address=address,
            port=info.port,
            properties=properties
        )
    
    def _notify_callbacks(self, service: NetworkService, action: str) -> None:
        """Notify all registered callbacks."""
        for callback in self.callbacks:
            try:
                callback(service, action)
            except Exception as e:
                pretty_log('ERROR', f'Error in network callback: {e}')
    
    def register_callback(self, callback: Callable[[NetworkService, str], None]) -> None:
        """Register a callback for service discovery events."""
        if callback not in self.callbacks:
            self.callbacks.append(callback)
    
    def unregister_callback(self, callback: Callable[[NetworkService, str], None]) -> None:
        """Unregister a callback."""
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    def get_services(self) -> List[NetworkService]:
        """Get all discovered services."""
        return list(self.services.values())
    
    def get_service_by_name(self, name: str) -> Optional[NetworkService]:
        """Get a service by name."""
        return self.services.get(name)
    
    def get_services_by_type(self, service_type: str) -> List[NetworkService]:
        """Get all services of a specific type."""
        return [srv for srv in self.services.values() if srv.type == service_type]
        
    def get_local_ip(self) -> str:
        """Get the local IP address of this machine.
        
        Returns:
            str: The local IP address as a string, or '127.0.0.1' if not connected
        """
        try:
            # Try to connect to an external host to determine the best interface
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                # Doesn't actually connect, just determines the best interface
                s.connect(('8.8.8.8', 80))
                return s.getsockname()[0]
        except Exception as e:
            pretty_log('WARNING', f'Could not determine local IP: {e}')
            
            # Fallback: try to get any non-localhost IP
            try:
                hostname = socket.gethostname()
                return socket.gethostbyname(hostname)
            except Exception as e:
                pretty_log('ERROR', f'Could not get hostname IP: {e}')
                return '127.0.0.1'

def get_network_info() -> Dict[str, Any]:
    """Get network information."""
    try:
        interfaces = psutil.net_if_addrs()
        stats = psutil.net_io_counters(pernic=True)
        
        result = {
            'interfaces': {},
            'default_gateway': None,
            'dns_servers': [],
            'hostname': socket.gethostname(),
            'ip_addresses': []
        }
        
        # Get interface details
        for name, addrs in interfaces.items():
            if name == 'lo':
                continue
                
            interface = {
                'name': name,
                'addresses': [],
                'stats': {}
            }
            
            for addr in addrs:
                if addr.family == socket.AF_INET:
                    interface['addresses'].append({
                        'type': 'ipv4',
                        'address': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': getattr(addr, 'broadcast', '')
                    })
                    result['ip_addresses'].append(addr.address)
                elif addr.family == socket.AF_INET6:
                    interface['addresses'].append({
                        'type': 'ipv6',
                        'address': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': getattr(addr, 'broadcast', '')
                    })
                elif addr.family == psutil.AF_LINK:
                    interface['mac'] = addr.address
            
            # Add interface stats if available
            if name in stats:
                interface['stats'] = {
                    'bytes_sent': stats[name].bytes_sent,
                    'bytes_recv': stats[name].bytes_recv,
                    'packets_sent': stats[name].packets_sent,
                    'packets_recv': stats[name].packets_recv,
                    'errin': stats[name].errin,
                    'errout': stats[name].errout,
                    'dropin': stats[name].dropin,
                    'dropout': stats[name].dropout
                }
            
            result['interfaces'][name] = interface
        
        # Get default gateway
        try:
            gateways = psutil.net_if_stats()
            for name, stats in gateways.items():
                if stats.isup and name in result['interfaces']:
                    # This is a simplification - getting the actual default gateway
                    # requires platform-specific code
                    result['default_gateway'] = '0.0.0.0'  # Placeholder
                    break
        except Exception as e:
            pretty_log('WARNING', f'Could not determine default gateway: {e}')
        
        # Get DNS servers (platform-specific)
        try:
            if hasattr(socket, 'getaddrinfo'):
                dns_servers = []
                for addr in ['8.8.8.8', '1.1.1.1']:  # Common public DNS servers
                    try:
                        socket.gethostbyname(addr)
                        dns_servers.append(addr)
                    except:
                        pass
                result['dns_servers'] = dns_servers
        except Exception as e:
            pretty_log('WARNING', f'Could not determine DNS servers: {e}')
        
        return result
    
    except Exception as e:
        pretty_log('ERROR', f'Failed to get network info: {e}')
        return {
            'error': str(e),
            'interfaces': {},
            'ip_addresses': []
        }

def discover_backend_server() -> Tuple[bool, Optional[str]]:
    """
    Try to discover the backend server on the local network.
    
    Returns:
        Tuple of (success, url_or_error)
    """
    try:
        # Try mDNS discovery first
        zeroconf = Zeroconf(ip_version=IPVersion.V4Only)
        browser = ServiceBrowser(zeroconf, "_labmonitor._tcp.local.")
        
        # Wait for a few seconds for discovery
        time.sleep(3)
        
        # Check if we found any services
        services = zeroconf.get_service_info("_labmonitor._tcp.local.")
        if services:
            address = services.parsed_addresses[0] if services.parsed_addresses else services.address
            port = services.port
            url = f"http://{address}:{port}"
            zeroconf.close()
            return True, url
        
        zeroconf.close()
        
        # Fall back to IP scanning if mDNS fails
        local_ip = socket.gethostbyname(socket.gethostname())
        network = ".".join(local_ip.split(".")[:-1]) + "."
        
        for i in range(1, 255):
            ip = network + str(i)
            if ip == local_ip:
                continue
                
            try:
                # Try common ports
                for port in [4000, 8000, 8080, 80, 443]:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.1)
                    result = sock.connect_ex((ip, port))
                    sock.close()
                    
                    if result == 0:
                        # Port is open, try to connect to the API
                        url = f"http://{ip}:{port}"
                        try:
                            response = requests.get(f"{url}/api/status", timeout=1)
                            if response.status_code == 200 and 'LabMonitor' in response.text:
                                return True, url
                        except:
                            continue
            except:
                continue
        
        return False, "Could not discover backend server"
        
    except Exception as e:
        return False, f"Discovery failed: {str(e)}"
