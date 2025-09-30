"""
Network Discovery Module for LabMonitor Agent

Provides mDNS-based service discovery for local network (offline/LAN) operation.
Allows agents to discover backend servers and other services on the local network
without requiring internet connectivity.
"""

import socket
import threading
import time
import logging
import json
from typing import Dict, List, Optional, Callable, Any
from zeroconf import ServiceInfo, Zeroconf, ServiceBrowser, ServiceListener, IPVersion
import netifaces
import ifaddr
from urllib.parse import urlparse

# Configure logging
logger = logging.getLogger("network_discovery")

class NetworkService:
    """Represents a discovered network service."""
    
    def __init__(self, name: str, type_: str, address: str, port: int, properties: Dict[str, str]):
        self.name = name
        self.type = type_
        self.address = address
        self.port = port
        self.properties = properties or {}
    
    def __str__(self) -> str:
        return f"{self.name} ({self.type}) at {self.address}:{self.port}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert service to a dictionary."""
        return {
            'name': self.name,
            'type': self.type,
            'address': self.address,
            'port': self.port,
            'properties': self.properties
        }
    
    @classmethod
    def from_service_info(cls, info: ServiceInfo) -> 'NetworkService':
        """Create a NetworkService from a zeroconf ServiceInfo object."""
        # Get the first IPv4 address
        address = socket.inet_ntoa(info.addresses[0]) if info.addresses else info.parsed_addresses[0]
        
        return cls(
            name=info.name,
            type_=info.type,
            address=address,
            port=info.port,
            properties={
                key.decode() if isinstance(key, bytes) else key: 
                value.decode() if isinstance(value, bytes) else value
                for key, value in (info.properties or {}).items()
            }
        )


class ServiceDiscoveryListener(ServiceListener):
    """Listener for mDNS service discovery events."""
    
    def __init__(self, service_type: str, callback: Optional[Callable[[NetworkService, str], None]] = None):
        self.service_type = service_type
        self.callback = callback
        self.services: Dict[str, NetworkService] = {}
    
    def add_service(self, zeroconf: Zeroconf, type_: str, name: str) -> None:
        """Called when a new service is discovered."""
        try:
            info = zeroconf.get_service_info(type_, name)
            if info:
                service = NetworkService.from_service_info(info)
                self.services[name] = service
                logger.info(f"Discovered service: {service}")
                if self.callback:
                    self.callback(service, 'added')
        except Exception as e:
            logger.error(f"Error processing discovered service {name}: {e}")
    
    def update_service(self, zeroconf: Zeroconf, type_: str, old_name: str, new_name: str) -> None:
        """Called when a service is updated."""
        if old_name in self.services:
            service = self.services.pop(old_name)
            self.add_service(zeroconf, type_, new_name)
            logger.info(f"Service updated: {old_name} -> {new_name}")
    
    def remove_service(self, zeroconf: Zeroconf, type_: str, name: str) -> None:
        """Called when a service is removed."""
        if name in self.services:
            service = self.services.pop(name)
            logger.info(f"Service removed: {service}")
            if self.callback:
                self.callback(service, 'removed')


class NetworkDiscovery:
    """Network discovery service using mDNS (zeroconf)."""
    
    # Service type for LabMonitor backend
    SERVICE_TYPE = "_labmonitor._tcp.local."
    
    def __init__(self, service_name: str = None, port: int = None, properties: Dict[str, str] = None):
        """Initialize network discovery.
        
        Args:
            service_name: Name to advertise this service as (hostname if None)
            port: Port to advertise (None to only discover, not advertise)
            properties: Additional properties to advertise with the service
        """
        self.zeroconf = Zeroconf(ip_version=IPVersion.V4Only)
        self.service_name = service_name or socket.gethostname().split('.')[0]
        self.port = port
        self.properties = properties or {}
        self.service_info = None
        self.browser = None
        self.listeners: Dict[str, ServiceDiscoveryListener] = {}
        self.running = False
    
    def start(self) -> None:
        """Start the discovery service."""
        if self.running:
            return
            
        self.running = True
        
        # Advertise this service if port is specified
        if self.port is not None:
            self._register_service()
        
        # Start browsing for services
        self.browser = ServiceBrowser(
            self.zeroconf, 
            [self.SERVICE_TYPE],
            handlers=[self._on_service_state_change]
        )
        
        logger.info(f"Network discovery started (advertising: {self.port is not None})")
    
    def stop(self) -> None:
        """Stop the discovery service."""
        if not self.running:
            return
            
        self.running = False
        
        # Unregister our service
        if self.service_info:
            try:
                self.zeroconf.unregister_service(self.service_info)
                logger.info("Service unregistered")
            except Exception as e:
                logger.error(f"Error unregistering service: {e}")
            self.service_info = None
        
        # Close the browser
        if self.browser:
            self.browser.cancel()
            self.browser = None
        
        # Close zeroconf
        self.zeroconf.close()
        
        logger.info("Network discovery stopped")
    
    def _register_service(self) -> None:
        """Register this service with mDNS."""
        if not self.port:
            return
            
        try:
            # Get all local IP addresses
            addresses = []
            for iface in ifaddr.get_adapters():
                for ip in iface.ips:
                    if ip.is_IPv4 and not ip.ip.startswith('127.'):
                        addresses.append(socket.inet_aton(ip.ip))
            
            if not addresses:
                logger.warning("No non-local IPv4 addresses found for mDNS advertisement")
                return
            
            # Create service info
            service_type = self.SERVICE_TYPE
            service_name = f"{self.service_name}.{service_type}"
            
            self.service_info = ServiceInfo(
                service_type,
                service_name,
                addresses=addresses,
                port=self.port,
                properties=self.properties,
                server=socket.gethostname() + ".local.",
            )
            
            # Register the service
            self.zeroconf.register_service(self.service_info)
            logger.info(f"Registered service: {service_name} on port {self.port}")
            
        except Exception as e:
            logger.error(f"Failed to register service: {e}")
    
    def _on_service_state_change(self, zeroconf: Zeroconf, service_type: str, name: str, state_change: str) -> None:
        """Handle service state changes from the browser."""
        # Forward to all listeners for this service type
        for listener in self.listeners.values():
            if listener.service_type == service_type:
                if state_change == 'add':
                    listener.add_service(zeroconf, service_type, name)
                elif state_change == 'remove':
                    listener.remove_service(zeroconf, service_type, name)
                elif state_change == 'update':
                    listener.update_service(zeroconf, service_type, name, name)
    
    def add_service_listener(self, service_type: str, callback: Optional[Callable[[NetworkService, str], None]] = None) -> ServiceDiscoveryListener:
        """Add a listener for a specific service type."""
        if service_type not in self.listeners:
            listener = ServiceDiscoveryListener(service_type, callback)
            self.listeners[service_type] = listener
            
            # Browse for this service type
            ServiceBrowser(
                self.zeroconf, 
                service_type, 
                handlers=[self._on_service_state_change],
                listener=listener
            )
            
            logger.info(f"Added listener for service type: {service_type}")
            return listener
        return self.listeners[service_type]
    
    def remove_service_listener(self, service_type: str) -> None:
        """Remove a service listener."""
        if service_type in self.listeners:
            del self.listeners[service_type]
            logger.info(f"Removed listener for service type: {service_type}")
    
    def get_services(self, service_type: str = None) -> List[NetworkService]:
        """Get all discovered services, optionally filtered by type."""
        services = []
        for listener in self.listeners.values():
            if service_type is None or listener.service_type == service_type:
                services.extend(list(listener.services.values()))
        return services
    
    def find_service(self, name: str, service_type: str = None) -> Optional[NetworkService]:
        """Find a specific service by name."""
        for service in self.get_services(service_type):
            if service.name == name or service.name.startswith(f"{name}."):
                return service
        return None
    
    def get_local_ips(self) -> List[str]:
        """Get all local IP addresses (excluding localhost)."""
        ips = []
        for iface in netifaces.interfaces():
            addrs = netifaces.ifaddresses(iface)
            if netifaces.AF_INET in addrs:
                for addr in addrs[netifaces.AF_INET]:
                    ip = addr['addr']
                    if ip != '127.0.0.1' and not ip.startswith('169.254.'):  # Skip localhost and link-local
                        ips.append(ip)
        return ips
    
    @classmethod
    def is_likely_labmonitor_service(cls, service: 'NetworkService') -> bool:
        """Check if a discovered service is likely a LabMonitor backend."""
        return (service.type == cls.SERVICE_TYPE and 
                'version' in service.properties and 
                service.properties.get('type') == 'labmonitor')


def discover_labmonitor_backends(timeout: float = 5.0) -> List[NetworkService]:
    """Discover LabMonitor backend services on the local network.
    
    Args:
        timeout: How long to wait for responses (in seconds)
        
    Returns:
        List of discovered backend services
    """
    services = []
    
    def on_service_change(service: NetworkService, change_type: str) -> None:
        if change_type == 'added' and NetworkDiscovery.is_likely_labmonitor_service(service):
            services.append(service)
    
    # Create a temporary discovery instance
    discovery = NetworkDiscovery()
    listener = discovery.add_service_listener(NetworkDiscovery.SERVICE_TYPE, on_service_change)
    
    try:
        # Start discovery
        discovery.start()
        
        # Wait for services to be discovered
        time.sleep(timeout)
        
        # Return only LabMonitor backend services
        return [s for s in services if NetworkDiscovery.is_likely_labmonitor_service(s)]
        
    finally:
        discovery.stop()


if __name__ == "__main__":
    # Example usage
    import json
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("Discovering LabMonitor backends on the local network...")
    backends = discover_labmonitor_backends()
    
    if backends:
        print("\nDiscovered backends:")
        for i, backend in enumerate(backends, 1):
            print(f"\n{i}. {backend.name}")
            print(f"   Address: {backend.address}:{backend.port}")
            print(f"   Properties: {json.dumps(backend.properties, indent=4)}")
    else:
        print("No backends found on the local network.")
