#!/usr/bin/env python3
"""
LabMonitor Agent v2.0 Test Script
This script tests the enhanced agent functionality
"""

import sys
import os
import json
import time
import subprocess
from pathlib import Path

def test_dependencies():
    """Test if all required dependencies are installed."""
    print("🔍 Testing dependencies...")
    
    required_packages = ['psutil', 'requests', 'urllib3']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} - OK")
        except ImportError:
            print(f"❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Install with: pip3 install " + " ".join(missing_packages))
        return False
    
    print("✅ All dependencies installed")
    return True

def test_agent_file():
    """Test if agent file exists and is readable."""
    print("\n🔍 Testing agent file...")
    
    agent_file = "lab_agent_v2.py"
    if not os.path.exists(agent_file):
        print(f"❌ Agent file not found: {agent_file}")
        return False
    
    try:
        with open(agent_file, 'r') as f:
            content = f.read()
            if "class LabMonitorAgent" in content:
                print("✅ Agent file found and readable")
                return True
            else:
                print("❌ Agent file doesn't contain expected content")
                return False
    except Exception as e:
        print(f"❌ Error reading agent file: {e}")
        return False

def test_config_file():
    """Test configuration file."""
    print("\n🔍 Testing configuration file...")
    
    config_file = "agent_config.json"
    if not os.path.exists(config_file):
        print(f"❌ Configuration file not found: {config_file}")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        required_keys = ['agent_info', 'server', 'logging', 'monitoring', 'security']
        missing_keys = []
        
        for key in required_keys:
            if key not in config:
                missing_keys.append(key)
        
        if missing_keys:
            print(f"❌ Missing configuration keys: {', '.join(missing_keys)}")
            return False
        
        print("✅ Configuration file is valid")
        return True
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in configuration file: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading configuration file: {e}")
        return False

def test_system_metrics():
    """Test system metrics collection."""
    print("\n🔍 Testing system metrics...")
    
    try:
        import psutil
        
        # Test CPU
        cpu_percent = psutil.cpu_percent(interval=1)
        print(f"✅ CPU Usage: {cpu_percent}%")
        
        # Test Memory
        memory = psutil.virtual_memory()
        print(f"✅ Memory Usage: {memory.percent}%")
        
        # Test Disk
        disk = psutil.disk_usage('/')
        print(f"✅ Disk Usage: {disk.percent}%")
        
        # Test Network
        network = psutil.net_io_counters()
        print(f"✅ Network I/O: {network.bytes_sent} bytes sent, {network.bytes_recv} bytes received")
        
        return True
    except Exception as e:
        print(f"❌ Error collecting system metrics: {e}")
        return False

def test_agent_import():
    """Test if agent can be imported."""
    print("\n🔍 Testing agent import...")
    
    try:
        # Add current directory to path
        sys.path.insert(0, os.getcwd())
        
        # Import agent module
        from lab_agent_v2 import LabMonitorAgent
        
        print("✅ Agent class imported successfully")
        return True
    except Exception as e:
        print(f"❌ Error importing agent: {e}")
        return False

def test_agent_initialization():
    """Test agent initialization."""
    print("\n🔍 Testing agent initialization...")
    
    try:
        from lab_agent_v2 import LabMonitorAgent
        
        # Initialize agent with test parameters
        agent = LabMonitorAgent(
            server_url="http://localhost:4000",
            device_name="Test-PC",
            lab_name="Test-Lab",
            config_file="agent_config.json"
        )
        
        print("✅ Agent initialized successfully")
        print(f"   Device Name: {agent.device_name}")
        print(f"   Lab Name: {agent.lab_name}")
        print(f"   Server URL: {agent.server_url}")
        print(f"   Agent ID: {agent.agent_id}")
        
        return True
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        return False

def test_network_connectivity():
    """Test network connectivity."""
    print("\n🔍 Testing network connectivity...")
    
    try:
        import requests
        
        # Test basic connectivity
        response = requests.get("http://httpbin.org/get", timeout=5)
        if response.status_code == 200:
            print("✅ Internet connectivity - OK")
        else:
            print(f"❌ Internet connectivity failed: {response.status_code}")
            return False
        
        # Test local server (if available)
        try:
            response = requests.get("http://localhost:4000/api/health", timeout=3)
            if response.status_code == 200:
                print("✅ Local server connectivity - OK")
            else:
                print(f"⚠️  Local server responded with: {response.status_code}")
        except requests.exceptions.RequestException:
            print("⚠️  Local server not available (expected if not running)")
        
        return True
    except Exception as e:
        print(f"❌ Error testing network connectivity: {e}")
        return False

def test_file_permissions():
    """Test file permissions and directories."""
    print("\n🔍 Testing file permissions...")
    
    # Test directories
    directories = ['logs', 'backups', 'config']
    for directory in directories:
        if not os.path.exists(directory):
            try:
                os.makedirs(directory)
                print(f"✅ Created directory: {directory}")
            except Exception as e:
                print(f"❌ Failed to create directory {directory}: {e}")
                return False
        else:
            print(f"✅ Directory exists: {directory}")
    
    # Test write permissions
    test_file = "logs/test_write.log"
    try:
        with open(test_file, 'w') as f:
            f.write("Test write permission")
        os.remove(test_file)
        print("✅ Write permissions - OK")
    except Exception as e:
        print(f"❌ Write permission test failed: {e}")
        return False
    
    return True

def test_agent_functionality():
    """Test basic agent functionality."""
    print("\n🔍 Testing agent functionality...")
    
    try:
        from lab_agent_v2 import LabMonitorAgent
        
        agent = LabMonitorAgent(
            server_url="http://localhost:4000",
            device_name="Test-PC",
            lab_name="Test-Lab"
        )
        
        # Test system metrics collection
        metrics = agent.get_system_metrics()
        if 'cpu' in metrics and 'memory' in metrics:
            print("✅ System metrics collection - OK")
        else:
            print("❌ System metrics collection failed")
            return False
        
        # Test IP address detection
        ip = agent._get_local_ip()
        if ip and ip != "127.0.0.1":
            print(f"✅ IP address detection - OK ({ip})")
        else:
            print(f"⚠️  IP address detection: {ip}")
        
        return True
    except Exception as e:
        print(f"❌ Error testing agent functionality: {e}")
        return False

def run_all_tests():
    """Run all tests."""
    print("🧪 LabMonitor Agent v2.0 Test Suite")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Agent File", test_agent_file),
        ("Configuration", test_config_file),
        ("System Metrics", test_system_metrics),
        ("Agent Import", test_agent_import),
        ("Agent Initialization", test_agent_initialization),
        ("Network Connectivity", test_network_connectivity),
        ("File Permissions", test_file_permissions),
        ("Agent Functionality", test_agent_functionality)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test error: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Agent is ready to use.")
        print("\n🚀 Next steps:")
        print("1. Start your LabMonitor server")
        print("2. Run: python3 lab_agent_v2.py <server_url> <device_name> <lab_name>")
        print("3. Or use: ./start_agent.sh")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("1. Install missing dependencies: pip3 install psutil requests urllib3")
        print("2. Check file permissions and network connectivity")
        print("3. Verify configuration file format")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1) 