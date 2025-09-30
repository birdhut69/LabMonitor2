"""
Application settings and state management.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, Set
from dataclasses import dataclass, field, asdict

@dataclass
class Settings:
    """
    Application settings and state management.
    """
    # Core settings
    config: Dict[str, Any] = field(default_factory=dict)
    device_id: Optional[str] = None
    is_running: bool = False
    offline_mode: bool = False
    
    # Feature flags
    exam_mode_active: bool = False
    screen_viewing_active: bool = False
    broadcast_mode_active: bool = False
    
    # State tracking
    blocked_processes: set = field(default_factory=set)
    allowed_websites: set = field(default_factory=set)
    
    def update_from_config(self, config: Dict[str, Any]) -> None:
        """Update settings from configuration."""
        self.config = config
        self.offline_mode = config.get('OFFLINE_MODE', False)
        
        # Update blocked processes
        blocked = config.get('BLOCKED_PROCESSES', [])
        self.blocked_processes = set(p.lower() for p in blocked)
        
        # Update allowed websites
        allowed = config.get('ALLOWED_WEBSITES', [])
        self.allowed_websites = set(allowed)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return {
            'device_id': self.device_id,
            'is_running': self.is_running,
            'offline_mode': self.offline_mode,
            'exam_mode_active': self.exam_mode_active,
            'screen_viewing_active': self.screen_viewing_active,
            'broadcast_mode_active': self.broadcast_mode_active,
            'blocked_processes': list(self.blocked_processes),
            'allowed_websites': list(self.allowed_websites),
            'blocked_processes': list(self.blocked_processes),
            'allowed_websites': list(self.allowed_websites)
        }
    
    def save(self, file_path: str = 'labmonitor_settings.json') -> bool:
        """Save settings to a JSON file."""
        try:
            # Create directory if it doesn't exist
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w') as f:
                json.dump(self.to_dict(), f, indent=2)
            return True
        except (IOError, TypeError) as e:
            print(f"Error saving settings: {e}")
            return False
            
    @classmethod
    def load(cls, file_path: str = 'labmonitor_settings.json') -> 'Settings':
        """Load settings from a JSON file."""
        if not os.path.exists(file_path):
            return cls()
            
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                settings = cls()
                # Update settings from loaded data
                for key, value in data.items():
                    if hasattr(settings, key):
                        if key in ('blocked_processes', 'allowed_websites') and isinstance(value, list):
                            setattr(settings, key, set(value))
                        else:
                            setattr(settings, key, value)
                return settings
        except (IOError, json.JSONDecodeError) as e:
            print(f"Error loading settings: {e}")
            return cls()
        return settings
