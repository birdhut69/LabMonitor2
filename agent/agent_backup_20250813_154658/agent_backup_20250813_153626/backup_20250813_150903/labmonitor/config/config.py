"""
Configuration management for LabMonitor agent.
Handles loading, saving, and validating configuration.
"""

import os
import json
from typing import Dict, Any
from ..utils.logging import pretty_log

# Default configuration values
DEFAULT_CONFIG = {
    # Core settings
    'BACKEND_URL': 'http://localhost:4000/api',
    'LAB_NAME': 'Default Lab',
    'REPORT_INTERVAL': 30,  # seconds
    'COMMAND_POLL_INTERVAL': 5,  # seconds
    'LOG_LEVEL': 'INFO',
    'RETRY_ATTEMPTS': 3,
    'RETRY_DELAY': 2,  # seconds
    
    # Network settings
    'AUTO_DISCOVER_BACKEND': True,
    'MDNS_DISCOVERY_ENABLED': True,
    'OFFLINE_MODE': False,
    'HEARTBEAT_INTERVAL': 60,  # seconds
    
    # Security settings
    'ENABLE_SECURITY': True,
    'BLOCKED_PROCESSES': [],
    'ALLOWED_WEBSITES': [],
    
    # Feature toggles
    'ENABLE_SCREEN_VIEWING': True,
    'ENABLE_EXAM_MODE': True,
    'ENABLE_REMOTE_COMMANDS': True,
    
    # Resource limits
    'MAX_CPU_USAGE': 80,  # percentage
    'MAX_MEMORY_USAGE': 85,  # percentage
    'MAX_DISK_USAGE': 90,  # percentage
    
    # Paths
    'CONFIG_FILE': 'lab_agent_config.json',
    'OFFLINE_DATA_FILE': 'lab_agent_offline_data.json',
    'LOG_FILE': 'labmonitor_agent.log'
}

def load_config(config_file: str = None) -> Dict[str, Any]:
    """
    Load configuration from file with validation.
    
    Args:
        config_file: Path to configuration file. If None, uses default from DEFAULT_CONFIG.
        
    Returns:
        dict: Loaded configuration
    """
    config = DEFAULT_CONFIG.copy()
    
    if config_file is None:
        config_file = config.get('CONFIG_FILE', 'lab_agent_config.json')
    
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                user_config = json.load(f)
                # Only update existing keys to prevent security issues
                for key, value in user_config.items():
                    if key in config:
                        config[key] = value
                    else:
                        pretty_log('WARNING', f'Unknown config key: {key}')
            
            pretty_log('SUCCESS', f'Configuration loaded from {config_file}')
        else:
            pretty_log('INFO', f'No config file found at {config_file}, using defaults')
            
    except Exception as e:
        pretty_log('ERROR', f'Failed to load config: {e}. Using defaults')
    
    return config

def save_config(config: Dict[str, Any], config_file: str = None) -> bool:
    """
    Save configuration to file.
    
    Args:
        config: Configuration dictionary to save
        config_file: Path to save configuration. If None, uses path from config.
        
    Returns:
        bool: True if successful, False otherwise
    """
    if config_file is None:
        config_file = config.get('CONFIG_FILE', 'lab_agent_config.json')
    
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(os.path.abspath(config_file)), exist_ok=True)
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        
        pretty_log('SUCCESS', f'Configuration saved to {config_file}')
        return True
        
    except Exception as e:
        pretty_log('ERROR', f'Failed to save config: {e}')
        return False
