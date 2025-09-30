#!/usr/bin/env python3
"""
LabMonitor Final Agent Test Suite
Comprehensive testing for all agent features and functionality
"""

import sys
import os
import json
import time
import subprocess
import platform
from datetime import datetime

# Add current directory to path to import from lab_agent.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_banner():
    """Print test banner"""
    print("=" * 70)
    print("🧪 LabMonitor Final Agent - Comprehensive Test Suite")
    print("=" * 70)
    print("Testing all features and functionality of the final agent")
    print("=" * 70)

def test_imports():
    """Test all required imports"""
    print("\n📦 Testing imports...")
    
    required_modules = [
        'requests',
        'psutil', 
        'websocket',
        'PIL',
        'json',
        'time',
        'signal',
        'socket',
        'platform',
        'subprocess',
        'threading',
        'tempfile',
        'datetime',
        'base64',
        'io'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed imports: {', '.join(failed_imports)}")
        return False
    else:
        print("\n✅ All imports successful")
        return True

def test_agent_import():
    """Test importing the final agent"""
    print("\n🔧 Testing agent import...")
    
    try:
        from lab_agent import (
    pretty_log, get_local_ip, get_network_info, discover_backend_server,
    load_config, save_config, check_system_resources, get_system_info,
    get_status, register_device, update_status, poll_commands,
    kill_process, block_process, unblock_process, start_exam_mode,
    stop_exam_mode, block_websites, unblock_websites, take_screenshot,
    send_message_to_screen, run_command, handle_command
)
        print("✅ Agent functions imported successfully")
        return True
    except Exception as e:
        print(f"❌ Agent import failed: {e}")
        return False

def test_network_functions():
    """Test network-related functions"""
    print("\n🌐 Testing network functions...")
    
    try:
        from lab_agent import get_local_ip, get_network_info, discover_backend_server
        
        # Test local IP detection
        local_ip = get_local_ip()
        print(f"✅ Local IP: {local_ip}")
        
        # Test network info
        network_info = get_network_info()
        print(f"✅ Network interfaces: {len(network_info)}")
        for info in network_info:
            print(f"   {info['interface']}: {info['ip']}")
        
        # Test backend discovery (will fail if no backend, but should not crash)
        try:
            backend_url = discover_backend_server()
            if backend_url:
                print(f"✅ Backend discovered: {backend_url}")
            else:
                print("⚠️ No backend discovered (expected in test environment)")
        except Exception as e:
            print(f"⚠️ Backend discovery test: {e}")
        
        return True
    except Exception as e:
        print(f"❌ Network functions failed: {e}")
        return False

def test_system_functions():
    """Test system-related functions"""
    print("\n💻 Testing system functions...")
    
    try:
        from lab_agent import get_system_info, get_status, check_system_resources
        
        # Test system info
        system_info = get_system_info()
        print(f"✅ System info: {system_info.get('platform', 'Unknown')} {system_info.get('platformVersion', 'Unknown')}")
        print(f"   Hostname: {system_info.get('hostname', 'Unknown')}")
        print(f"   Local IP: {system_info.get('localIP', 'Unknown')}")
        
        # Test status
        status = get_status()
        print(f"✅ Status: {status.get('status', 'Unknown')}")
        print(f"   CPU: {status.get('cpu', 0)}%")
        print(f"   Memory: {status.get('memory', 0)}%")
        print(f"   Disk: {status.get('diskUsage', 0)}%")
        
        # Test resource check
        check_system_resources()
        print("✅ Resource check completed")
        
        return True
    except Exception as e:
        print(f"❌ System functions failed: {e}")
        return False

def test_configuration():
    """Test configuration management"""
    print("\n⚙️ Testing configuration...")
    
    try:
        from lab_agent import load_config, save_config, DEFAULT_CONFIG
        
        # Test default config
        print(f"✅ Default config loaded: {len(DEFAULT_CONFIG)} settings")
        
        # Test config loading
        config = load_config()
        print(f"✅ Config loaded: {len(config)} settings")
        
        # Test config saving
        save_config()
        print("✅ Config saved successfully")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_security_functions():
    """Test security-related functions"""
    print("\n🔒 Testing security functions...")
    
    try:
        from lab_agent import block_process, unblock_process, kill_process
        
        # Test process blocking (safe test)
        test_process = "test_process_that_doesnt_exist"
        result = block_process(test_process)
        print(f"✅ Process blocking: {result}")
        
        # Test process unblocking
        result = unblock_process(test_process)
        print(f"✅ Process unblocking: {result}")
        
        # Test process killing (safe test)
        result = kill_process("nonexistent_process")
        print(f"✅ Process killing (safe test): {result}")
        
        return True
    except Exception as e:
        print(f"❌ Security functions failed: {e}")
        return False

def test_website_blocking():
    """Test website blocking functions"""
    print("\n🌐 Testing website blocking...")
    
    try:
        from lab_agent import block_websites, unblock_websites, flush_dns_cache
        
        # Test website blocking (safe test)
        test_sites = ["test.example.com"]
        result = block_websites(test_sites)
        print(f"✅ Website blocking: {result}")
        
        # Test DNS cache flush
        result = flush_dns_cache()
        print(f"✅ DNS cache flush: {result}")
        
        # Test website unblocking
        result = unblock_websites()
        print(f"✅ Website unblocking: {result}")
        
        return True
    except Exception as e:
        print(f"❌ Website blocking failed: {e}")
        return False

def test_exam_mode():
    """Test exam mode functions"""
    print("\n📝 Testing exam mode...")
    
    try:
        from lab_agent import start_exam_mode, stop_exam_mode
        
        # Test exam mode start (safe test)
        test_params = {
            'blocklist': ['test_process'],
            'websites': ['test.example.com'],
            'duration': 60
        }
        result = start_exam_mode(test_params)
        print(f"✅ Exam mode start: {result}")
        
        # Test exam mode stop
        result = stop_exam_mode({})
        print(f"✅ Exam mode stop: {result}")
        
        return True
    except Exception as e:
        print(f"❌ Exam mode failed: {e}")
        return False

def test_screenshot():
    """Test screenshot functionality"""
    print("\n📸 Testing screenshot...")
    
    try:
        from lab_agent import take_screenshot
        
        # Test screenshot (may fail without display, but should not crash)
        try:
            result = take_screenshot()
            print(f"✅ Screenshot: {result}")
        except Exception as e:
            print(f"⚠️ Screenshot test: {e} (expected in headless environment)")
        
        return True
    except Exception as e:
        print(f"❌ Screenshot test failed: {e}")
        return False

def test_message_display():
    """Test message display functionality"""
    print("\n💬 Testing message display...")
    
    try:
        from lab_agent import send_message_to_screen
        
        # Test message display (may fail without display, but should not crash)
        try:
            result = send_message_to_screen("Test message from LabMonitor Agent", "Test")
            print(f"✅ Message display: {result}")
        except Exception as e:
            print(f"⚠️ Message display test: {e} (expected in headless environment)")
        
        return True
    except Exception as e:
        print(f"❌ Message display failed: {e}")
        return False

def test_command_execution():
    """Test command execution"""
    print("\n⚡ Testing command execution...")
    
    try:
        from lab_agent import run_command
        
        # Test safe command
        if platform.system() == "Windows":
            result = run_command("echo Test command")
        else:
            result = run_command("echo 'Test command'")
        
        print(f"✅ Command execution: {result}")
        
        return True
    except Exception as e:
        print(f"❌ Command execution failed: {e}")
        return False

def test_offline_functionality():
    """Test offline functionality"""
    print("\n📱 Testing offline functionality...")
    
    try:
        from lab_agent import save_offline_data, load_offline_data, sync_offline_data
        
        # Test offline data functions
        save_offline_data()
        print("✅ Offline data save")
        
        load_offline_data()
        print("✅ Offline data load")
        
        sync_offline_data()
        print("✅ Offline data sync")
        
        return True
    except Exception as e:
        print(f"❌ Offline functionality failed: {e}")
        return False

def test_agent_startup():
    """Test agent startup simulation"""
    print("\n🚀 Testing agent startup simulation...")
    
    try:
        from lab_agent import main
        
        # Test that main function exists and is callable
        if callable(main):
            print("✅ Main function is callable")
            return True
        else:
            print("❌ Main function is not callable")
            return False
    except Exception as e:
        print(f"❌ Agent startup test failed: {e}")
        return False

def run_performance_test():
    """Run basic performance test"""
    print("\n⚡ Running performance test...")
    
    try:
        start_time = time.time()
        
        # Test multiple function calls
        from lab_agent import get_system_info, get_status, get_local_ip
        
        for i in range(10):
            get_system_info()
            get_status()
            get_local_ip()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"✅ Performance test completed in {duration:.2f} seconds")
        print(f"   Average time per iteration: {duration/10:.3f} seconds")
        
        return True
    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return False

def main():
    """Main test function"""
    print_banner()
    
    tests = [
        ("Import Test", test_imports),
        ("Agent Import", test_agent_import),
        ("Network Functions", test_network_functions),
        ("System Functions", test_system_functions),
        ("Configuration", test_configuration),
        ("Security Functions", test_security_functions),
        ("Website Blocking", test_website_blocking),
        ("Exam Mode", test_exam_mode),
        ("Screenshot", test_screenshot),
        ("Message Display", test_message_display),
        ("Command Execution", test_command_execution),
        ("Offline Functionality", test_offline_functionality),
        ("Agent Startup", test_agent_startup),
        ("Performance Test", run_performance_test),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"🧪 Running: {test_name}")
        print(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"\nResult: {status}")
        except Exception as e:
            print(f"\n❌ Test error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 Test Results Summary")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed! The final agent is ready for deployment.")
    elif passed >= total * 0.8:
        print("\n⚠️ Most tests passed. The agent should work with minor issues.")
    else:
        print("\n❌ Multiple tests failed. Please check the implementation.")
    
    return passed == total

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1) 