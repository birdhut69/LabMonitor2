#!/usr/bin/env python3
"""
LabMonitor Agent - Main Entry Point
"""

import os
import sys
import signal
import argparse
from pathlib import Path

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from labmonitor.agent import LabMonitorAgent
from labmonitor.utils.logging import pretty_log

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='LabMonitor Agent')
    parser.add_argument(
        '--config',
        type=str,
        default='lab_agent_config.json',
        help='Path to configuration file (default: lab_agent_config.json)'
    )
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='INFO',
        help='Set the logging level (default: INFO)'
    )
    return parser.parse_args()

def signal_handler(sig, frame):
    """Handle termination signals."""
    pretty_log('INFO', 'Shutting down...')
    sys.exit(0)

def main():
    """Main entry point for the LabMonitor agent."""
    # Parse command line arguments
    args = parse_arguments()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Check if config file exists
        config_path = Path(args.config)
        if not config_path.exists():
            pretty_log('WARNING', f'Config file not found: {config_path}')
            pretty_log('INFO', 'Using default configuration')
            config_path = None
        
        # Create and start the agent
        pretty_log('INFO', 'Starting LabMonitor Agent...')
        agent = LabMonitorAgent(config_path=config_path)
        
        # Override log level if specified
        if args.log_level:
            agent.config['LOG_LEVEL'] = args.log_level
        
        if agent.start():
            # Keep the main thread alive
            while agent.running:
                try:
                    # Check for agent health or perform periodic tasks here
                    time.sleep(1)
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    pretty_log('ERROR', f'Unexpected error: {e}')
                    break
        
        # Stop the agent
        agent.stop()
        return 0
    
    except Exception as e:
        pretty_log('CRITICAL', f'Fatal error: {e}', icon='💥')
        return 1

if __name__ == '__main__':
    sys.exit(main())
