"""
Logging utilities for LabMonitor agent.
"""

import os
import sys
import logging
import logging.handlers
from typing import Optional, Dict, Any
from datetime import datetime

# Log level names and their corresponding colors
LOG_LEVELS = {
    'DEBUG': '\033[36m',      # Cyan
    'INFO': '\033[32m',       # Green
    'WARNING': '\033[33m',    # Yellow
    'ERROR': '\033[31m',      # Red
    'CRITICAL': '\033[41m',   # Red background
    'SUCCESS': '\033[32m',    # Green
    'SECURITY': '\033[35m',   # Magenta
    'COMMAND': '\033[34m',    # Blue
    'EXAM': '\033[33m',       # Yellow
}

# Reset color
RESET = '\033[0m'

# Icons for different log levels
LOG_ICONS = {
    'DEBUG': '🐛',
    'INFO': 'ℹ️',
    'WARNING': '⚠️',
    'ERROR': '❌',
    'CRITICAL': '🔥',
    'SUCCESS': '✅',
    'SECURITY': '🔒',
    'COMMAND': '💻',
    'EXAM': '📝',
}

def setup_logging(log_file: str = None, log_level: str = 'INFO', max_bytes: int = 5*1024*1024, backup_count: int = 5) -> None:
    """
    Set up logging configuration.
    
    Args:
        log_file: Path to log file. If None, logs to console only.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        max_bytes: Maximum log file size in bytes before rotation.
        backup_count: Number of backup log files to keep.
    """
    # Convert log level to uppercase
    log_level = log_level.upper()
    
    # Validate log level
    if log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
        log_level = 'INFO'
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))
    
    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Add console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Add file handler if log file is specified
    if log_file:
        try:
            # Create directory if it doesn't exist
            log_dir = os.path.dirname(log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
            
            # Create file handler with rotation
            file_handler = logging.handlers.RotatingFileHandler(
                log_file, maxBytes=max_bytes, backupCount=backup_count
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
            logger.info(f'Logging to file: {log_file}')
        except Exception as e:
            logger.error(f'Failed to set up file logging: {e}')
    
    # Log startup message
    logger.info('=' * 50)
    logger.info(f'LabMonitor Agent - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    logger.info(f'Python {sys.version.split()[0]} on {sys.platform}')
    logger.info(f'Log level: {log_level}')
    logger.info('=' * 50)

def pretty_log(level: str, message: str, icon: str = None) -> None:
    """
    Print a pretty log message with colors and icons.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL, SUCCESS, SECURITY, COMMAND, EXAM).
        message: Log message.
        icon: Optional icon to display before the message.
    """
    level = level.upper()
    
    # Get color for the log level
    color = LOG_LEVELS.get(level, LOG_LEVELS['INFO'])
    
    # Get icon if not provided
    if icon is None:
        icon = LOG_ICONS.get(level, ' ' * 3)  # Default to spaces if no icon found
    
    # Format the message
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_message = f"{timestamp} {color}{icon} {message}{RESET}"
    
    # Print to console
    print(log_message)
    
    # Also log to the standard logging system
    log_func = getattr(logging, level.lower(), logging.info)
    log_func(message)

def log_to_file(message: str, log_file: str, max_size: int = 5*1024*1024, backup_count: int = 5) -> bool:
    """
    Log a message to a file with rotation.
    
    Args:
        message: Message to log.
        log_file: Path to log file.
        max_size: Maximum log file size in bytes before rotation.
        backup_count: Number of backup log files to keep.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Create directory if it doesn't exist
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
        
        # Create file handler with rotation
        handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=max_size, backupCount=backup_count
        )
        
        # Create formatter and add it to the handler
        formatter = logging.Formatter('%(asctime)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
        handler.setFormatter(formatter)
        
        # Create logger and add handler
        logger = logging.getLogger('file_logger')
        logger.setLevel(logging.INFO)
        
        # Clear existing handlers
        for h in logger.handlers[:]:
            logger.removeHandler(h)
        
        logger.addHandler(handler)
        
        # Log the message
        logger.info(message)
        
        # Remove handler to prevent duplicate messages
        logger.removeHandler(handler)
        
        return True
    except Exception as e:
        print(f"Error writing to log file: {e}")
        return False
