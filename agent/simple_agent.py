#!/usr/bin/env python3
"""
Simple LabMonitor Agent

A minimal version that focuses on connecting to the dashboard.
"""

import os
import sys
import json
import time
import socket
import logging
import platform
from datetime import datetime
from typing import Dict, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("labmonitor")

# Default configuration
DEFAULT_CONFIG = {
    "BACKEND_URL": "http://localhost:5173/api",
    "DEVICE_NAME": socket.gethostname(),
    "REPORT_INTERVAL": 60,
    "LOG_LEVEL": "INFO",
    "VERSION": "1.0.0"
}

class SimpleAgent:
    """A simple agent that reports to the dashboard."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the agent with configuration."""
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        self.device_id = None
        self.running = False
        
        # Set log level
        log_level = getattr(logging, self.config["LOG_LEVEL"].upper(), logging.INFO)
        logger.setLevel(log_level)
        
        logger.info("=" * 50)
        logger.info(f"Simple LabMonitor Agent v{self.config['VERSION']}")
        logger.info(f"Python {platform.python_version()} on {platform.system()}")
        logger.info(f"Backend URL: {self.config['BACKEND_URL']}")
    
    def start(self):
        """Start the agent."""
        if self.running:
            logger.warning("Agent is already running")
            return
            
        self.running = True
        logger.info("Starting agent...")
        
        # Register device
        if not self._register_device():
            logger.error("Failed to register device")
            return False
            
        # Main loop
        try:
            while self.running:
                # Get system status
                status = self._get_system_status()
                
                # Report status
                if not self._report_status(status):
                    logger.warning("Failed to report status")
                
                # Wait for next report
                time.sleep(self.config["REPORT_INTERVAL"])
                
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            self.running = False
    
    def _register_device(self) -> bool:
        """Register this device with the backend."""
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/devices/register"
        
        device_info = {
            'name': self.config['DEVICE_NAME'],
            'type': 'lab_pc',
            'os': f"{platform.system()} {platform.release()}",
            'ip': socket.gethostbyname(socket.gethostname()),
            'last_seen': datetime.utcnow().isoformat()
        }
        
        logger.info(f"Registering device with backend: {url}")
        logger.debug(f"Device info: {device_info}")
        
        try:
            # Try with requests if available
            try:
                import requests
                response = requests.post(url, json=device_info, timeout=10)
                logger.debug(f"Registration response: {response.status_code} - {response.text}")
                
                if response.status_code in [200, 201]:
                    data = response.json()
                    self.device_id = data.get('_id') or data.get('deviceId')
                    if self.device_id:
                        logger.info(f"Device registered successfully with ID: {self.device_id}")
                        return True
                    else:
                        logger.error("No device ID in registration response")
                else:
                    logger.error(f"Registration failed: {response.status_code} - {response.text}")
            
            # Fallback to urllib
            except ImportError:
                logger.warning("requests module not found, using urllib")
                import urllib.request
                
                req = urllib.request.Request(
                    url,
                    data=json.dumps(device_info).encode('utf-8'),
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                
                with urllib.request.urlopen(req, timeout=10) as response:
                    if response.status in [200, 201]:
                        data = json.loads(response.read().decode('utf-8'))
                        self.device_id = data.get('_id') or data.get('deviceId')
                        if self.device_id:
                            logger.info(f"Device registered successfully with ID: {self.device_id}")
                            return True
                        else:
                            logger.error("No device ID in registration response")
                    else:
                        logger.error(f"Registration failed: {response.status} - {response.reason}")
            
        except Exception as e:
            logger.error(f"Error during device registration: {e}")
        
        return False
    
    def _get_system_status(self) -> Dict[str, Any]:
        """Get basic system status information."""
        import psutil
        
        # Get CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Get memory usage
        memory = psutil.virtual_memory()
        
        # Get disk usage
        disk = psutil.disk_usage('/')
        
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'disk_percent': disk.percent,
            'online': True
        }
    
    def _report_status(self, status: Dict[str, Any]) -> bool:
        """Report status to the backend."""
        if not self.device_id:
            logger.error("No device ID available, cannot report status")
            return False
            
        url = f"{self.config['BACKEND_URL'].rstrip('/')}/devices/{self.device_id}/status"
        
        # Add agent info to status
        status.update({
            'agent_version': self.config['VERSION'],
            'device_name': self.config['DEVICE_NAME']
        })
        
        logger.debug(f"Reporting status to {url}")
        logger.debug(f"Status: {status}")
        
        try:
            # Try with requests if available
            try:
                import requests
                response = requests.post(url, json=status, timeout=10)
                logger.debug(f"Status response: {response.status_code} - {response.text}")
                return response.status_code in [200, 201]
                
            # Fallback to urllib
            except ImportError:
                logger.warning("requests module not found, using urllib")
                import urllib.request
                
                req = urllib.request.Request(
                    url,
                    data=json.dumps(status).encode('utf-8'),
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                
                with urllib.request.urlopen(req, timeout=10) as response:
                    return response.status in [200, 201]
                    
        except Exception as e:
            logger.error(f"Error reporting status: {e}")
            return False

def main():
    """Main entry point."""
    # Load config from file if it exists
    config = {}
    config_path = os.path.join(os.path.dirname(__file__), 'agent_config.json')
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config.update(json.load(f))
            logger.info(f"Loaded configuration from {config_path}")
        except Exception as e:
            logger.error(f"Error loading config file: {e}")
    
    # Create and start the agent
    agent = SimpleAgent(config)
    agent.start()

if __name__ == "__main__":
    main()
