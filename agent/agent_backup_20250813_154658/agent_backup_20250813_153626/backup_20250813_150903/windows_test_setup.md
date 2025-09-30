# LabMonitor Agent - Windows Testing Setup Guide

## 🖥️ **Prerequisites**

### **1. Python Installation**
- Download and install Python 3.7+ from [python.org](https://python.org)
- Ensure Python is added to PATH during installation
- Verify installation: `python --version`

### **2. Required Python Packages**
```cmd
pip install requests psutil websocket-client pillow
```

### **3. Administrator Privileges**
- You'll need admin rights for full feature testing
- Right-click Command Prompt/PowerShell → "Run as Administrator"

## 🚀 **Quick Start Testing**

### **Method 1: Automated Installation (Recommended)**

1. **Download the agent files** to your Windows laptop
2. **Open PowerShell as Administrator**
3. **Navigate to the agent directory**
4. **Run the PowerShell installer:**
   ```powershell
   .\install_agent.ps1 -BackendUrl "http://your-backend-url:4000/api" -LabName "Test Lab"
   ```

### **Method 2: Manual Setup for Testing**

1. **Create test directory:**
   ```cmd
   mkdir C:\LabMonitorTest
   cd C:\LabMonitorTest
   ```

2. **Copy agent files:**
   ```cmd
   copy "path\to\agent\lab_agent.py" "lab_agent.py"
   copy "path\to\agent\lab_agent_config.json" "lab_agent_config.json"
   ```

3. **Create test configuration:**
   ```json
   {
       "BACKEND_URL": "http://your-backend-url:4000/api",
       "LAB_NAME": "Test Lab",
       "REPORT_INTERVAL": 30,
       "COMMAND_POLL_INTERVAL": 5,
       "LOG_LEVEL": "INFO",
       "RETRY_ATTEMPTS": 3,
       "RETRY_DELAY": 2,
       "AUTO_START": false,
       "UPDATE_CHECK": false,
       "MAX_CPU_PERCENT": 80,
       "MAX_MEMORY_PERCENT": 85,
       "SCREEN_VIEWING_INTERVAL": 5000,
       "EXAM_MONITORING_INTERVAL": 10,
       "PROCESS_SCAN_LIMIT": 100,
       "ENABLE_RESOURCE_PROTECTION": true
   }
   ```

## 🧪 **Testing Features**

### **1. Basic Agent Test**
```cmd
python lab_agent.py
```

### **2. Comprehensive Test Suite**
```cmd
python test_final_agent.py
```

### **3. Individual Feature Tests**
```cmd
# Test auto-discovery
python test_auto_discovery.py

# Test command execution
python test_command.py

# Test messaging
python test_message.py
```

## 📋 **Testable Features**

### **Core Monitoring**
- ✅ System resource monitoring (CPU, Memory, Disk)
- ✅ Process monitoring and control
- ✅ Network connectivity monitoring
- ✅ Device registration and status updates

### **Security Features**
- ✅ Process blocking/unblocking
- ✅ Website blocking
- ✅ USB device control
- ✅ Screenshot prevention
- ✅ Task Manager disable/enable

### **Exam Mode**
- ✅ Full-screen exam mode
- ✅ Application blocking
- ✅ Internet blocking
- ✅ USB blocking
- ✅ Screenshot prevention

### **Screen Viewing**
- ✅ Real-time screenshot capture
- ✅ Image compression and upload
- ✅ Remote screen monitoring

### **Communication**
- ✅ Backend communication
- ✅ Command polling and execution
- ✅ Message display on screen
- ✅ Activity logging

### **Offline Capabilities**
- ✅ Offline data storage
- ✅ Data synchronization when online
- ✅ Heartbeat monitoring

## 🔧 **Troubleshooting**

### **Common Issues**

1. **Python not found:**
   - Ensure Python is installed and in PATH
   - Try: `python --version`

2. **Permission denied:**
   - Run as Administrator
   - Check Windows Defender settings

3. **Backend connection failed:**
   - Verify backend URL is correct
   - Check network connectivity
   - Ensure backend server is running

4. **Import errors:**
   - Install missing packages: `pip install package_name`
   - Check Python version compatibility

### **Log Files**
- Agent logs: `C:\Program Files\LabMonitor\logs\agent.log`
- Test logs: Check console output

## 📊 **Performance Testing**

### **Resource Usage Test**
```cmd
python -c "
import psutil
import time
from lab_agent import check_system_resources, should_throttle_operations

for i in range(10):
    resources = check_system_resources()
    throttle = should_throttle_operations()
    print(f'CPU: {resources[\"cpu_percent\"]}%, Memory: {resources[\"memory_percent\"]}%, Throttle: {throttle}')
    time.sleep(5)
"
```

### **Network Test**
```cmd
python -c "
from lab_agent import discover_backend_server, check_backend_connection

# Test backend discovery
backend = discover_backend_server()
print(f'Discovered backend: {backend}')

# Test connection
status = check_backend_connection()
print(f'Connection status: {status}')
"
```

## 🎯 **Advanced Testing Scenarios**

### **1. Exam Mode Simulation**
```cmd
python -c "
from lab_agent import start_exam_mode, stop_exam_mode

# Start exam mode
start_exam_mode({'duration': 60, 'strict': True})

# Wait 30 seconds
import time
time.sleep(30)

# Stop exam mode
stop_exam_mode({})
"
```

### **2. Process Control Test**
```cmd
python -c "
from lab_agent import block_process, unblock_process, kill_process

# Block notepad
block_process('notepad.exe')

# Try to kill blocked process
kill_process('notepad.exe')

# Unblock process
unblock_process('notepad.exe')
"
```

### **3. Website Blocking Test**
```cmd
python -c "
from lab_agent import block_websites, unblock_websites

# Block test websites
block_websites(['google.com', 'facebook.com'])

# Wait 10 seconds
import time
time.sleep(10)

# Unblock websites
unblock_websites()
"
```

## 📈 **Monitoring Dashboard**

After successful installation, you can monitor the agent through:
- Backend web interface
- Log files
- Windows Task Manager
- PowerShell commands

### **Check Agent Status**
```cmd
tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *lab_agent*"
```

### **View Logs**
```cmd
type "C:\Program Files\LabMonitor\logs\agent.log"
```

## 🚀 **Production Deployment**

Once testing is complete, for production deployment:

1. **Use the automated installer:**
   ```cmd
   install_agent.bat
   ```

2. **Configure as Windows Service:**
   - Agent will start automatically on boot
   - Runs silently in background
   - Auto-restart on failure

3. **Monitor through backend:**
   - Real-time device status
   - Remote control capabilities
   - Centralized management

## 📞 **Support**

For issues or questions:
- Check log files for error details
- Verify network connectivity
- Ensure all prerequisites are met
- Test with minimal configuration first 