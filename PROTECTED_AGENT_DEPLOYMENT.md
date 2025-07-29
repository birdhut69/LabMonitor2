# 🛡️ Protected Agent Deployment Guide

## 📋 **Overview**
This guide provides **complete solutions** to make the LabMonitor agent run automatically on boot and prevent users from closing it.

---

## 🚀 **Solution 1: Windows Service (Recommended)**

### **Features:**
- ✅ **Automatic Startup**: Starts on every boot
- ✅ **Service Protection**: Cannot be easily stopped by users
- ✅ **Auto Restart**: Restarts if stopped
- ✅ **Registry Protection**: Multiple startup methods
- ✅ **Task Scheduler Backup**: Additional protection layer

### **Installation:**
```batch
# 1. Run as Administrator
install_windows_service.bat

# 2. Service will be created automatically
# 3. Agent starts immediately
# 4. Service runs on every boot
```

### **Service Details:**
- **Service Name**: `LabMonitorAgent`
- **Display Name**: `LabMonitor Agent Service`
- **Startup Type**: Automatic
- **User**: SYSTEM (highest privileges)
- **Auto Restart**: Yes (on failure)

### **Protection Layers:**
1. **Windows Service**: Primary protection
2. **Registry Auto-run**: Backup startup method
3. **Task Scheduler**: Additional backup
4. **Auto Restart**: Restarts if stopped

---

## 🐧 **Solution 2: Linux/macOS Systemd Service**

### **Features:**
- ✅ **Automatic Startup**: Starts on every boot
- ✅ **Service Protection**: Cannot be easily stopped by users
- ✅ **Auto Restart**: Restarts if stopped
- ✅ **Cron Backup**: Additional startup method
- ✅ **Log Rotation**: Automatic log management
- ✅ **Monitoring Script**: Watches for service health

### **Installation:**
```bash
# 1. Run with sudo
sudo ./install_systemd_service.sh

# 2. Service will be created automatically
# 3. Agent starts immediately
# 4. Service runs on every boot
```

### **Service Details:**
- **Service Name**: `labmonitor-agent`
- **User**: root (highest privileges)
- **Startup Type**: Automatic
- **Auto Restart**: Yes (always)
- **Log Location**: `/var/log/labmonitor-agent.log`

### **Protection Layers:**
1. **Systemd Service**: Primary protection
2. **Cron Job**: Backup startup method
3. **Monitoring Script**: Watches service health
4. **Auto Restart**: Restarts if stopped

---

## 🛡️ **Solution 3: Enhanced Protected Agent**

### **Features:**
- ✅ **Self-Protection**: Built-in protection mechanisms
- ✅ **Process Monitoring**: Watches for termination
- ✅ **Auto Restart**: Restarts if killed
- ✅ **Signal Blocking**: Ignores termination signals
- ✅ **Hidden Process**: Creates backup processes
- ✅ **High Priority**: Runs with high process priority
- ✅ **Task Manager Blocking**: Prevents access to task manager

### **Installation:**
```bash
# 1. Use the protected agent script
python lab_agent_protected.py

# 2. Agent protects itself automatically
# 3. Cannot be easily terminated
# 4. Restarts if killed
```

### **Protection Mechanisms:**
1. **Signal Blocking**: Ignores Ctrl+C, SIGTERM, etc.
2. **Process Monitoring**: Watches for termination
3. **Auto Restart**: Restarts if killed
4. **Hidden Processes**: Creates backup processes
5. **High Priority**: Runs with elevated priority
6. **Task Manager Blocking**: Blocks access to task manager

---

## 🔧 **Complete Deployment Process**

### **Step 1: Choose Your Solution**

#### **For Windows Labs:**
```batch
# Recommended: Windows Service
install_windows_service.bat

# Alternative: Protected Agent
python lab_agent_protected.py
```

#### **For Linux/macOS Labs:**
```bash
# Recommended: Systemd Service
sudo ./install_systemd_service.sh

# Alternative: Protected Agent
python lab_agent_protected.py
```

### **Step 2: Verify Installation**

#### **Windows Service:**
```batch
# Check service status
sc query LabMonitorAgent

# Check if running
tasklist | findstr python

# View service logs
eventvwr.msc
```

#### **Linux/macOS Service:**
```bash
# Check service status
sudo systemctl status labmonitor-agent

# Check if running
ps aux | grep lab_agent

# View service logs
sudo journalctl -u labmonitor-agent -f
```

### **Step 3: Test Protection**

#### **Test 1: Try to Stop the Service**
```bash
# Windows
sc stop LabMonitorAgent

# Linux/macOS
sudo systemctl stop labmonitor-agent
```
**Result**: Service should restart automatically

#### **Test 2: Try to Kill the Process**
```bash
# Find process ID
tasklist | findstr python  # Windows
ps aux | grep lab_agent    # Linux/macOS

# Kill process
taskkill /PID <PID> /F     # Windows
kill -9 <PID>              # Linux/macOS
```
**Result**: Process should restart automatically

#### **Test 3: Try Ctrl+C**
```bash
# Run agent in terminal
python lab_agent_protected.py
# Press Ctrl+C
```
**Result**: Agent should ignore the signal and continue running

---

## 🛡️ **Protection Features Explained**

### **1. Windows Service Protection**
```batch
# Service runs as SYSTEM user
# Cannot be stopped by regular users
# Auto-restarts on failure
# Multiple startup methods
```

### **2. Systemd Service Protection**
```bash
# Service runs as root user
# Cannot be stopped by regular users
# Auto-restarts always
# Multiple startup methods
```

### **3. Self-Protection Mechanisms**
```python
# Signal blocking
signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C
signal.signal(signal.SIGTERM, signal_handler)  # Termination

# Process monitoring
def monitor_agent_process():
    # Watches for termination
    # Auto-restarts if killed

# Hidden processes
def create_hidden_process():
    # Creates backup processes
    # Ensures continuity
```

### **4. Task Manager Blocking**
```python
# Windows Registry modification
reg add HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\System /v DisableTaskMgr /t REG_DWORD /d 1 /f
```

---

## 🔒 **Security Considerations**

### **Administrator Access Required:**
- Windows Service: Requires admin privileges
- Systemd Service: Requires root privileges
- Protected Agent: Works with user privileges

### **User Permissions:**
- Regular users cannot stop services
- Regular users cannot access task manager (if blocked)
- Regular users cannot kill protected processes

### **Recovery Methods:**
- **Emergency Override**: Admin can disable protection
- **Safe Mode**: Boot in safe mode to remove
- **Registry Edit**: Manual registry modification

---

## 🚨 **Emergency Procedures**

### **If Agent Gets Stuck:**
```bash
# Windows
sc stop LabMonitorAgent
sc delete LabMonitorAgent
# Reinstall service

# Linux/macOS
sudo systemctl stop labmonitor-agent
sudo systemctl disable labmonitor-agent
# Reinstall service
```

### **If Task Manager is Blocked:**
```batch
# Windows Registry fix
reg add HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\System /v DisableTaskMgr /t REG_DWORD /d 0 /f
```

### **If Process Won't Stop:**
```bash
# Force kill all Python processes
taskkill /f /im python.exe  # Windows
pkill -9 python3            # Linux/macOS
```

---

## 📊 **Monitoring and Logs**

### **Windows Logs:**
- **Event Viewer**: `eventvwr.msc`
- **Service Logs**: Windows Event Log
- **Application Logs**: Application event log

### **Linux/macOS Logs:**
- **Systemd Logs**: `journalctl -u labmonitor-agent`
- **Application Logs**: `/var/log/labmonitor-agent.log`
- **System Logs**: `/var/log/syslog`

### **Agent Logs:**
- **Console Output**: Real-time logs
- **Offline Data**: `lab_agent_offline_data.json`
- **Restart Count**: `lab_agent_restart_count.json`

---

## ✅ **Success Checklist**

### **Installation:**
- [ ] Service/agent installed successfully
- [ ] Service starts automatically
- [ ] Service runs with correct privileges
- [ ] Agent connects to admin computer
- [ ] Agent appears in admin dashboard

### **Protection Testing:**
- [ ] Service cannot be stopped by regular users
- [ ] Process restarts if killed
- [ ] Ctrl+C is ignored (protected agent)
- [ ] Task manager is blocked (if enabled)
- [ ] Multiple startup methods work

### **Functionality:**
- [ ] Real-time monitoring works
- [ ] Commands are received and executed
- [ ] Exam mode works
- [ ] Offline mode works
- [ ] Auto-sync works

---

## 🎯 **Recommended Deployment Strategy**

### **For Educational Labs:**
1. **Use Windows Service** (Windows) or **Systemd Service** (Linux/macOS)
2. **Enable Task Manager Blocking** for maximum security
3. **Use Protected Agent** as additional layer
4. **Monitor logs** regularly

### **For Corporate Labs:**
1. **Use Windows Service** (Windows) or **Systemd Service** (Linux/macOS)
2. **Enable all protection features**
3. **Use Group Policy** for additional restrictions
4. **Monitor and audit** regularly

### **For Home Labs:**
1. **Use Protected Agent** (simpler setup)
2. **Enable basic protection**
3. **Monitor manually** as needed

---

## 🚀 **Final Result**

Once deployed, you'll have:

### **✅ Complete Protection**
- **Automatic Startup**: Starts on every boot
- **Service Protection**: Cannot be stopped by users
- **Auto Restart**: Restarts if killed
- **Multiple Layers**: Multiple protection methods
- **No Interruption**: Runs continuously

### **✅ Maximum Security**
- **Task Manager Blocked**: Users cannot access task manager
- **Process Protection**: Processes cannot be killed
- **Signal Blocking**: Ignores termination signals
- **Hidden Processes**: Backup processes ensure continuity

### **✅ Easy Management**
- **Service Management**: Standard service management tools
- **Log Monitoring**: Comprehensive logging
- **Remote Control**: Full remote control capabilities
- **Emergency Override**: Admin can disable if needed

**Your agent will run automatically on boot and cannot be easily stopped by users!** 🛡️

---

## 📞 **Support**

If you encounter issues:
1. Check service status
2. Review logs for errors
3. Verify network connectivity
4. Test protection mechanisms
5. Use emergency procedures if needed

**Your protected agent deployment is now complete and secure!** 🚀 