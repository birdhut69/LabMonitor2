"""
Tests for the LabMonitor agent.
"""

import os
import sys
import time
import json
import tempfile
import unittest
from unittest.mock import patch, MagicMock

# Add the parent directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from labmonitor.agent import LabMonitorAgent
from labmonitor.config.config import DEFAULT_CONFIG

class TestLabMonitorAgent(unittest.TestCase):
    """Test cases for the LabMonitorAgent class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary config file
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config_path = os.path.join(self.temp_dir.name, 'test_config.json')
        
        # Create a minimal config
        self.config = DEFAULT_CONFIG.copy()
        self.config.update({
            'BACKEND_URL': 'http://test-backend:4000',
            'LOG_LEVEL': 'DEBUG',
            'REPORT_INTERVAL': 1,  # Faster testing
            'COMMAND_POLL_INTERVAL': 1,
            'ENABLE_SECURITY': True
        })
        
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f)
        
        # Create the agent with the test config
        self.agent = LabMonitorAgent(config_path=self.config_path)
    
    def tearDown(self):
        """Clean up after tests."""
        self.temp_dir.cleanup()
        if hasattr(self, 'agent') and hasattr(self.agent, 'running') and self.agent.running:
            self.agent.stop()
    
    def test_initialization(self):
        """Test agent initialization."""
        self.assertEqual(self.agent.config['BACKEND_URL'], 'http://test-backend:4000')
        self.assertEqual(self.agent.config['LOG_LEVEL'], 'DEBUG')
        self.assertFalse(self.agent.running)
    
    @patch('labmonitor.agent.LabMonitorAgent._start_backend_discovery')
    @patch('labmonitor.agent.LabMonitorAgent._start_status_reporting')
    @patch('labmonitor.agent.LabMonitorAgent._start_command_polling')
    def test_start(self, mock_polling, mock_reporting, mock_discovery):
        """Test starting the agent."""
        # Mock the security manager's start method
        self.agent.security_manager.start_monitoring = MagicMock()
        
        # Start the agent
        result = self.agent.start()
        
        # Verify the result
        self.assertTrue(result)
        self.assertTrue(self.agent.running)
        
        # Verify methods were called
        self.agent.security_manager.start_monitoring.assert_called_once()
        mock_discovery.assert_called_once()
        mock_reporting.assert_called_once()
        mock_polling.assert_called_once()
    
    @patch('labmonitor.agent.LabMonitorAgent._start_backend_discovery')
    @patch('labmonitor.agent.LabMonitorAgent._start_status_reporting')
    @patch('labmonitor.agent.LabMonitorAgent._start_command_polling')
    def test_stop(self, mock_polling, mock_reporting, mock_discovery):
        """Test stopping the agent."""
        # Mock the security manager's stop method
        self.agent.security_manager.stop_monitoring = MagicMock()
        
        # Start and then stop the agent
        self.agent.running = True
        self.agent.stop()
        
        # Verify the result
        self.assertFalse(self.agent.running)
        self.agent.security_manager.stop_monitoring.assert_called_once()
    
    def test_get_status(self):
        """Test getting system status."""
        # Mock the system monitor's get_status method
        mock_status = {
            'cpu_percent': 10.5,
            'memory_percent': 45.2,
            'disk_usage': 30.1,
            'processes': []
        }
        self.agent.system_monitor.get_status = MagicMock(return_value=mock_status)
        
        # Get the status
        status = self.agent.get_status()
        
        # Verify the result
        self.assertEqual(status['system'], mock_status)
        self.assertEqual(status['security']['exam_mode'], False)
        self.assertEqual(status['network']['online'], False)
    
    @patch('requests.post')
    def test_report_status_to_backend(self, mock_post):
        """Test reporting status to the backend."""
        # Set up the mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        # Set up test data
        test_status = {'test': 'status'}
        self.agent.settings.offline_mode = False
        self.agent.config['BACKEND_URL'] = 'http://test-backend:4000'
        
        # Call the method
        result = self.agent._report_status_to_backend(test_status)
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify the request was made with the correct arguments
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], 'http://test-backend:4000/api/status')
        self.assertEqual(kwargs['json'], test_status)
        self.assertEqual(kwargs['headers'], {'Content-Type': 'application/json'})
        self.assertEqual(kwargs['timeout'], 10)
    
    @patch('requests.get')
    def test_fetch_commands(self, mock_get):
        """Test fetching commands from the backend."""
        # Set up the mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {'type': 'test_command', 'data': {'param': 'value'}}
        ]
        mock_get.return_value = mock_response
        
        # Set up test data
        self.agent.settings.offline_mode = False
        self.agent.settings.device_id = 'test-device-123'
        self.agent.config['BACKEND_URL'] = 'http://test-backend:4000'
        
        # Call the method
        commands = self.agent._fetch_commands()
        
        # Verify the result
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]['type'], 'test_command')
        self.assertEqual(commands[0]['data']['param'], 'value')
        
        # Verify the request was made with the correct arguments
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], 'http://test-backend:4000/api/commands/test-device-123')
        self.assertEqual(kwargs['timeout'], 5)

if __name__ == '__main__':
    unittest.main()
