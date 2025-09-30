# LabMonitor Agent Deployment Guide

## 🚀 **Overview**

This guide explains how to deploy the LabMonitor agent on different operating systems with automatic startup and admin privileges. The agent will run silently in the background and automatically start when the system boots.

## 📋 **Prerequisites**

### **System Requirements**
- **Python 3.7+** installed on target devices
- **Network connectivity** to the LabMonitor backend server
- **Administrator/root privileges** for installation
- **Minimum 100MB** free disk space

### **Backend Server**
- LabMonitor backend server must be running and accessible
- Backend URL (e.g., `http://192.168.1.100:4000/api`)
- Lab name for device identification

## 🖥️ **Supported Operating Systems**

### **Linux (Ubuntu, Debian, CentOS, RHEL)**
- Uses systemd for service management
- Automatic startup on boot
- Root privileges required

### **macOS**
- Uses launchd for service management
- Automatic startup on boot
- Admin privileges required

### **Windows (Windows 10/11, Windows Server)**
- Uses Windows Services and Registry
- Automatic startup on boot
- Administrator privileges required

## 📦 **Installation Methods**

### **Method 1: Automated Installation Scripts**

#### **Linux/macOS Installation**

1. **Download the installation script:**
   ```bash
   wget https://your-server.com/deployment/install_agent.sh
   chmod +x install_agent.sh
   ```

2. **Run the installer with sudo:**
   ```bash
   sudo ./install_agent.sh
   ```

3. **Follow the prompts:**
   - Enter Backend URL (e.g., `http://192.168.1.100:4000/api`)
   - Enter Lab Name (e.g., `Computer Lab 1`)

4. **The script will:**
   - Install Python dependencies
   - Create agent directory (`/opt/labmonitor`)
   - Set up systemd/launchd service
   - Configure automatic startup
   - Create configuration files

#### **Windows Installation**

1. **Download the PowerShell script:**
   ```powershell
   Invoke-WebRequest -Uri "https://your-server.com/deployment/install_agent.ps1" -OutFile "install_agent.ps1"
   ```

2. **Run PowerShell as Administrator and execute:**
   ```powershell
   .\install_agent.ps1 -BackendUrl "http://192.168.1.100:4000/api" -LabName "Computer Lab 1"
   ```

3. **Alternative: Use the batch file:**
   ```cmd
   install_agent.bat
   ```

### **Method 2: Manual Installation**

#### **Linux Manual Installation**

1. **Create agent directory:**
   ```bash
   sudo mkdir -p /opt/labmonitor
   sudo mkdir -p /opt/labmonitor/logs
   ```

2. **Copy agent files:**
   ```bash
   sudo cp lab_agent_updated.py /opt/labmonitor/labmonitor-agent.py
   sudo chmod +x /opt/labmonitor/labmonitor-agent.py
   ```

3. **Create configuration file:**
   ```bash
   sudo tee /opt/labmonitor/lab_agent_config.json > /dev/null << EOF
   {
       "BACKEND_URL": "http://192.168.1.100:4000/api",
       "LAB_NAME": "Computer Lab 1",
       "REPORT_INTERVAL": 30,
       "COMMAND_POLL_INTERVAL": 5,
       "LOG_LEVEL": "INFO",
       "RETRY_ATTEMPTS": 3,
       "RETRY_DELAY": 2,
       "AUTO_START": true,
       "UPDATE_CHECK": true,
       "MAX_CPU_PERCENT": 80,
       "MAX_MEMORY_PERCENT": 85,
       "SCREEN_VIEWING_INTERVAL": 5000,
       "EXAM_MONITORING_INTERVAL": 10,
       "PROCESS_SCAN_LIMIT": 100,
       "ENABLE_RESOURCE_PROTECTION": true
   }
   EOF
   ```

4. **Create systemd service:**
   ```bash
   sudo tee /etc/systemd/system/labmonitor-agent.service > /dev/null << EOF
   [Unit]
   Description=LabMonitor Agent
   After=network.target
   Wants=network.target

   [Service]
   Type=simple
   User=root
   Group=root
   WorkingDirectory=/opt/labmonitor
   ExecStart=/usr/bin/python3 /opt/labmonitor/labmonitor-agent.py
   Restart=always
   RestartSec=10
   StandardOutput=journal
   StandardError=journal
   SyslogIdentifier=labmonitor-agent

   [Install]
   WantedBy=multi-user.target
   EOF
   ```

5. **Enable and start service:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable labmonitor-agent
   sudo systemctl start labmonitor-agent
   ```

#### **Windows Manual Installation**

1. **Create agent directory:**
   ```cmd
   mkdir "C:\Program Files\LabMonitor"
   mkdir "C:\Program Files\LabMonitor\logs"
   ```

2. **Copy agent files:**
   ```cmd
   copy lab_agent_updated.py "C:\Program Files\LabMonitor\labmonitor-agent.py"
   ```

3. **Create configuration file:**
   ```cmd
   echo { > "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "BACKEND_URL": "http://192.168.1.100:4000/api", >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "LAB_NAME": "Computer Lab 1", >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "REPORT_INTERVAL": 30, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "COMMAND_POLL_INTERVAL": 5, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "LOG_LEVEL": "INFO", >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "RETRY_ATTEMPTS": 3, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "RETRY_DELAY": 2, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "AUTO_START": true, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "UPDATE_CHECK": true, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "MAX_CPU_PERCENT": 80, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "MAX_MEMORY_PERCENT": 85, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "SCREEN_VIEWING_INTERVAL": 5000, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "EXAM_MONITORING_INTERVAL": 10, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "PROCESS_SCAN_LIMIT": 100, >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo     "ENABLE_RESOURCE_PROTECTION": true >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   echo } >> "C:\Program Files\LabMonitor\lab_agent_config.json"
   ```

4. **Create startup script:**
   ```cmd
   echo @echo off > "C:\Program Files\LabMonitor\start_agent.bat"
   echo cd /d "C:\Program Files\LabMonitor" >> "C:\Program Files\LabMonitor\start_agent.bat"
   echo python labmonitor-agent.py >> "C:\Program Files\LabMonitor\logs\agent.log" 2>&1 >> "C:\Program Files\LabMonitor\start_agent.bat"
   ```

5. **Add to Windows startup:**
   ```cmd
   reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /t REG_SZ /d "\"C:\Program Files\LabMonitor\start_agent.bat\"" /f
   ```

## 🔧 **Configuration Options**

### **Agent Configuration File (`lab_agent_config.json`)**

```json
{
    "BACKEND_URL": "http://192.168.1.100:4000/api",
    "LAB_NAME": "Computer Lab 1",
    "REPORT_INTERVAL": 30,
    "COMMAND_POLL_INTERVAL": 5,
    "LOG_LEVEL": "INFO",
    "RETRY_ATTEMPTS": 3,
    "RETRY_DELAY": 2,
    "AUTO_START": true,
    "UPDATE_CHECK": true,
    "MAX_CPU_PERCENT": 80,
    "MAX_MEMORY_PERCENT": 85,
    "SCREEN_VIEWING_INTERVAL": 5000,
    "EXAM_MONITORING_INTERVAL": 10,
    "PROCESS_SCAN_LIMIT": 100,
    "ENABLE_RESOURCE_PROTECTION": true
}
```

### **Configuration Parameters**

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `BACKEND_URL` | LabMonitor backend server URL | Required | HTTP/HTTPS URL |
| `LAB_NAME` | Name of the lab/room | Required | String |
| `REPORT_INTERVAL` | Status update interval (seconds) | 30 | 10-300 |
| `COMMAND_POLL_INTERVAL` | Command polling interval (seconds) | 5 | 1-60 |
| `LOG_LEVEL` | Logging level | INFO | DEBUG, INFO, WARNING, ERROR |
| `RETRY_ATTEMPTS` | Connection retry attempts | 3 | 1-10 |
| `RETRY_DELAY` | Retry delay (seconds) | 2 | 1-30 |
| `AUTO_START` | Auto-start on boot | true | true/false |
| `UPDATE_CHECK` | Check for updates | true | true/false |
| `MAX_CPU_PERCENT` | Max CPU usage threshold | 80 | 50-95 |
| `MAX_MEMORY_PERCENT` | Max memory usage threshold | 85 | 50-95 |
| `SCREEN_VIEWING_INTERVAL` | Screenshot interval (ms) | 5000 | 1000-10000 |
| `EXAM_MONITORING_INTERVAL` | Exam monitoring interval (s) | 10 | 5-60 |
| `PROCESS_SCAN_LIMIT` | Max processes to scan | 100 | 50-500 |
| `ENABLE_RESOURCE_PROTECTION` | Enable resource protection | true | true/false |

## 🚀 **Service Management**

### **Linux Service Commands**

```bash
# Start the service
sudo systemctl start labmonitor-agent

# Stop the service
sudo systemctl stop labmonitor-agent

# Restart the service
sudo systemctl restart labmonitor-agent

# Check service status
sudo systemctl status labmonitor-agent

# Enable auto-start
sudo systemctl enable labmonitor-agent

# Disable auto-start
sudo systemctl disable labmonitor-agent

# View logs
sudo journalctl -u labmonitor-agent -f
```

### **macOS Service Commands**

```bash
# Start the service
sudo launchctl start com.labmonitor.agent

# Stop the service
sudo launchctl stop com.labmonitor.agent

# Check service status
sudo launchctl list | grep labmonitor

# View logs
tail -f /opt/labmonitor/logs/agent.log
```

### **Windows Service Commands**

```cmd
# Start the service
net start LabMonitorAgent

# Stop the service
net stop LabMonitorAgent

# Check service status
sc query LabMonitorAgent

# View logs
type "C:\Program Files\LabMonitor\logs\agent.log"
```

## 📊 **Monitoring and Troubleshooting**

### **Check Agent Status**

1. **Verify service is running:**
   - Linux: `sudo systemctl status labmonitor-agent`
   - Windows: `sc query LabMonitorAgent`
   - macOS: `sudo launchctl list | grep labmonitor`

2. **Check agent logs:**
   - Linux: `sudo journalctl -u labmonitor-agent -f`
   - Windows: `type "C:\Program Files\LabMonitor\logs\agent.log"`
   - macOS: `tail -f /opt/labmonitor/logs/agent.log`

3. **Verify backend connectivity:**
   ```bash
   curl -s http://192.168.1.100:4000/api/health
   ```

### **Common Issues and Solutions**

#### **Agent Not Starting**
- Check Python installation: `python --version`
- Verify dependencies: `pip list | grep -E "(requests|psutil|websocket-client|pillow)"`
- Check file permissions: `ls -la /opt/labmonitor/`

#### **Connection Issues**
- Verify backend URL is correct
- Check network connectivity: `ping 192.168.1.100`
- Verify firewall settings
- Check backend server is running

#### **Permission Issues**
- Ensure running with admin/root privileges
- Check file ownership: `ls -la /opt/labmonitor/`
- Verify service user permissions

#### **Resource Issues**
- Check system resources: `top`, `htop`, or Task Manager
- Verify disk space: `df -h`
- Check memory usage: `free -h`

## 🗑️ **Uninstallation**

### **Linux/macOS Uninstallation**

```bash
# Stop and disable service
sudo systemctl stop labmonitor-agent
sudo systemctl disable labmonitor-agent

# Remove service file
sudo rm /etc/systemd/system/labmonitor-agent.service
sudo systemctl daemon-reload

# Remove agent directory
sudo rm -rf /opt/labmonitor
```

### **Windows Uninstallation**

```cmd
# Stop service
net stop LabMonitorAgent

# Remove from startup
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /f

# Remove service
sc delete LabMonitorAgent

# Remove agent directory
rmdir /s /q "C:\Program Files\LabMonitor"
```

### **Using Uninstall Scripts**

The installation scripts create uninstall scripts:

- Linux/macOS: `/opt/labmonitor/uninstall.sh`
- Windows: `C:\Program Files\LabMonitor\uninstall.bat`

## 🔒 **Security Considerations**

### **File Permissions**
- Agent files should be owned by root/admin
- Log files should be readable by admin only
- Configuration files should be protected

### **Network Security**
- Use HTTPS for backend communication
- Implement firewall rules
- Use VPN for remote access

### **Service Security**
- Run service with minimal privileges
- Implement service isolation
- Regular security updates

## 📈 **Performance Optimization**

### **Resource Usage**
- Monitor CPU and memory usage
- Adjust polling intervals based on network capacity
- Enable resource protection features

### **Network Optimization**
- Use local backend servers
- Implement connection pooling
- Optimize data transfer

### **Log Management**
- Implement log rotation
- Monitor log file sizes
- Regular log cleanup

## 🔄 **Updates and Maintenance**

### **Agent Updates**
1. Stop the service
2. Backup configuration files
3. Update agent script
4. Restart the service

### **Configuration Updates**
1. Edit configuration file
2. Restart service to apply changes
3. Verify new settings

### **Backup and Recovery**
1. Regular configuration backups
2. Document custom settings
3. Test recovery procedures

## 📞 **Support and Documentation**

### **Log Files Location**
- Linux/macOS: `/opt/labmonitor/logs/`
- Windows: `C:\Program Files\LabMonitor\logs\`

### **Configuration Files**
- Agent config: `lab_agent_config.json`
- Service config: System service files

### **Troubleshooting Resources**
- Check agent logs for error messages
- Verify backend server status
- Test network connectivity
- Review system resources

---

**Note:** This deployment guide assumes you have administrative access to the target systems. Always test deployment procedures in a controlled environment before deploying to production systems. 