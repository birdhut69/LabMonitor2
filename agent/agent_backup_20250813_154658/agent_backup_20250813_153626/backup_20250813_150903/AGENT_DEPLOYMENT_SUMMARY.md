# LabMonitor Agent Deployment Summary

## 🎯 **Overview**

This document provides a complete guide on how to deploy the LabMonitor agent script on devices with automatic startup and admin privileges. The agent will run silently in the background without user interruption and automatically start when the system boots.

## 📁 **Deployment Files Created**

### **Installation Scripts**
- `deployment/install_agent.sh` - Linux/macOS installation script
- `deployment/install_agent.bat` - Windows batch installation script  
- `deployment/install_agent.ps1` - Windows PowerShell installation script
- `deployment/mass_deploy.py` - Mass deployment tool for multiple devices

### **Documentation**
- `deployment/DEPLOYMENT_GUIDE.md` - Comprehensive deployment guide
- `deployment/AGENT_DEPLOYMENT_SUMMARY.md` - This summary document

## 🚀 **Quick Start Guide**

### **For Linux/macOS Devices**

1. **Download and run the installer:**
   ```bash
   wget https://your-server.com/deployment/install_agent.sh
   chmod +x install_agent.sh
   sudo ./install_agent.sh
   ```

2. **Follow the prompts:**
   - Enter Backend URL: `http://192.168.1.100:4000/api`
   - Enter Lab Name: `Computer Lab 1`

3. **The agent will:**
   - Install automatically with admin privileges
   - Start automatically on boot
   - Run silently in the background
   - Connect to the LabMonitor backend

### **For Windows Devices**

1. **Download and run the PowerShell installer:**
   ```powershell
   # Run PowerShell as Administrator
   .\install_agent.ps1 -BackendUrl "http://192.168.1.100:4000/api" -LabName "Computer Lab 1"
   ```

2. **Or use the batch file:**
   ```cmd
   # Run Command Prompt as Administrator
   install_agent.bat
   ```

3. **The agent will:**
   - Install as a Windows service
   - Start automatically on boot
   - Run silently in the background
   - Connect to the LabMonitor backend

## 🔧 **How It Works**

### **Automatic Startup Mechanisms**

#### **Linux/macOS**
- **systemd service** (Linux): Creates a systemd service that starts on boot
- **launchd service** (macOS): Creates a launchd service that starts on boot
- **Service configuration**: Runs with root privileges, auto-restarts on failure
- **Logging**: Integrated with system logging (journalctl)

#### **Windows**
- **Windows Service**: Creates a Windows service that starts automatically
- **Registry startup**: Adds entry to Windows startup registry
- **VBS wrapper**: Uses VBScript for silent execution
- **Service recovery**: Auto-restarts on failure

### **Admin Privileges**

#### **Linux/macOS**
- **Service user**: Runs as root user
- **File permissions**: Owned by root, protected from user access
- **System integration**: Full system access for monitoring and control

#### **Windows**
- **Service account**: Runs as SYSTEM or Administrator
- **File permissions**: Protected from user modification
- **Registry access**: Full access to system registry

### **Background Operation**

#### **Silent Execution**
- **No user interface**: Runs completely in the background
- **No popups**: No dialogs or notifications to users
- **Resource efficient**: Minimal CPU and memory usage
- **Network resilient**: Handles network interruptions gracefully

#### **Automatic Recovery**
- **Auto-restart**: Service automatically restarts if it crashes
- **Connection retry**: Automatically retries backend connections
- **Offline mode**: Continues operation when backend is unavailable
- **Data buffering**: Stores data locally when offline

## 📊 **Agent Capabilities**

### **System Monitoring**
- **Process monitoring**: Tracks running processes
- **Resource monitoring**: CPU, memory, disk usage
- **Network monitoring**: Connection status and bandwidth
- **Screen capture**: Takes screenshots for monitoring

### **Exam Mode Features**
- **Process blocking**: Blocks unauthorized applications
- **Website blocking**: Blocks unauthorized websites
- **USB blocking**: Prevents USB device access
- **Screen locking**: Locks screen during exams
- **Screenshot prevention**: Prevents students from taking screenshots

### **Remote Control**
- **Command execution**: Receives and executes remote commands
- **System shutdown**: Remote shutdown capability
- **Message display**: Shows messages to users
- **File operations**: Remote file management

## 🔒 **Security Features**

### **Authentication**
- **JWT tokens**: Secure authentication with backend
- **Token refresh**: Automatic token renewal
- **Encrypted communication**: HTTPS/TLS encryption

### **Access Control**
- **Admin-only installation**: Requires administrator privileges
- **Protected files**: Agent files protected from user access
- **Service isolation**: Runs in isolated service context

### **Data Protection**
- **Local encryption**: Sensitive data encrypted locally
- **Secure transmission**: All data transmitted securely
- **Audit logging**: Comprehensive activity logging

## 📈 **Performance Optimization**

### **Resource Management**
- **CPU throttling**: Reduces activity when CPU usage is high
- **Memory protection**: Prevents excessive memory usage
- **Network optimization**: Efficient data transmission
- **Process limits**: Limits number of processes scanned

### **Configuration Options**
```json
{
    "REPORT_INTERVAL": 30,           // Status update interval (seconds)
    "COMMAND_POLL_INTERVAL": 5,      // Command polling interval (seconds)
    "MAX_CPU_PERCENT": 80,           // CPU usage threshold
    "MAX_MEMORY_PERCENT": 85,        // Memory usage threshold
    "SCREEN_VIEWING_INTERVAL": 5000, // Screenshot interval (milliseconds)
    "ENABLE_RESOURCE_PROTECTION": true
}
```

## 🛠️ **Management Commands**

### **Linux/macOS**
```bash
# Start the service
sudo systemctl start labmonitor-agent

# Stop the service
sudo systemctl stop labmonitor-agent

# Check status
sudo systemctl status labmonitor-agent

# View logs
sudo journalctl -u labmonitor-agent -f

# Enable auto-start
sudo systemctl enable labmonitor-agent
```

### **Windows**
```cmd
# Start the service
net start LabMonitorAgent

# Stop the service
net stop LabMonitorAgent

# Check status
sc query LabMonitorAgent

# View logs
type "C:\Program Files\LabMonitor\logs\agent.log"
```

## 🔄 **Mass Deployment**

### **Using the Mass Deployment Tool**

1. **Create deployment configuration:**
   ```bash
   python deployment/mass_deploy.py --create-sample
   ```

2. **Edit the configuration file:**
   ```json
   {
       "backend_url": "http://192.168.1.100:4000/api",
       "max_workers": 5,
       "devices": [
           {
               "ip": "192.168.1.101",
               "user": "admin",
               "os": "linux",
               "lab_name": "Computer Lab 1"
           }
       ]
   }
   ```

3. **Run mass deployment:**
   ```bash
   python deployment/mass_deploy.py deployment_config.json
   ```

### **Deployment Features**
- **Parallel deployment**: Deploy to multiple devices simultaneously
- **Progress tracking**: Real-time deployment progress
- **Error handling**: Comprehensive error reporting
- **Success reporting**: Detailed deployment reports

## 🚨 **Troubleshooting**

### **Common Issues**

#### **Agent Not Starting**
- Check Python installation: `python --version`
- Verify dependencies: `pip list | grep -E "(requests|psutil|websocket-client|pillow)"`
- Check service status: `systemctl status labmonitor-agent`

#### **Connection Issues**
- Verify backend URL is correct
- Check network connectivity: `ping 192.168.1.100`
- Verify firewall settings
- Check backend server is running

#### **Permission Issues**
- Ensure running with admin/root privileges
- Check file ownership: `ls -la /opt/labmonitor/`
- Verify service user permissions

### **Log Locations**
- **Linux/macOS**: `/opt/labmonitor/logs/agent.log`
- **Windows**: `C:\Program Files\LabMonitor\logs\agent.log`
- **System logs**: `journalctl -u labmonitor-agent`

## 🗑️ **Uninstallation**

### **Linux/macOS**
```bash
sudo /opt/labmonitor/uninstall.sh
```

### **Windows**
```cmd
"C:\Program Files\LabMonitor\uninstall.bat"
```

### **Manual Uninstallation**
- Stop the service
- Remove startup entries
- Delete agent directory
- Remove service files

## 📋 **Best Practices**

### **Deployment**
- Test in a controlled environment first
- Use consistent lab naming conventions
- Document all custom configurations
- Keep deployment scripts updated

### **Security**
- Use HTTPS for backend communication
- Implement firewall rules
- Regular security updates
- Monitor agent logs for suspicious activity

### **Performance**
- Monitor resource usage
- Adjust polling intervals based on network capacity
- Implement log rotation
- Regular maintenance and updates

## 📞 **Support**

### **Documentation**
- Complete deployment guide: `DEPLOYMENT_GUIDE.md`
- Agent configuration reference
- Troubleshooting guide

### **Logs and Monitoring**
- Agent logs for debugging
- System service logs
- Backend connection status
- Performance metrics

### **Updates**
- Regular agent updates
- Configuration updates
- Security patches
- Feature enhancements

---

## 🎯 **Summary**

The LabMonitor agent deployment system provides:

✅ **Automatic startup** - Agents start automatically on boot  
✅ **Admin privileges** - Full system access for monitoring  
✅ **Silent operation** - No user interruption or popups  
✅ **Cross-platform** - Works on Linux, macOS, and Windows  
✅ **Mass deployment** - Deploy to multiple devices simultaneously  
✅ **Security** - Protected files and secure communication  
✅ **Reliability** - Auto-restart and offline operation  
✅ **Monitoring** - Comprehensive logging and status tracking  

The agent will run continuously in the background, monitoring the system and responding to commands from the LabMonitor backend server, providing complete laboratory management capabilities without any user intervention. 