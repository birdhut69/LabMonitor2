"""
LabMonitor Configuration Module

This module handles configuration management for the LabMonitor agent.
"""

from .config import load_config, save_config, DEFAULT_CONFIG
from .settings import Settings

__all__ = ['load_config', 'save_config', 'DEFAULT_CONFIG', 'Settings']
