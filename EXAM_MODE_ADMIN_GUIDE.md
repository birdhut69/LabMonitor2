# LabMonitor - Exam Mode Administrative Access Guide

## 🔐 **Administrative Privileges Required**

**Important:** Exam mode features require administrative privileges to work properly on Windows and Linux systems. This guide explains how to run the system with proper permissions.

---

## 🪟 **Windows Administration Setup**

### **Running as Administrator**

#### **Method 1: Right-Click "Run as Administrator"**
1. Right-click on the command prompt or PowerShell
2. Select "Run as Administrator"
3. Navigate to your project directory
4. Run the agent and backend

#### **Method 2: Elevated Command Prompt**
```cmd
# Open Command Prompt as Administrator
# Navigate to project directory
cd "C:\path\to\your\project"

# Start backend with admin privileges
node backend/index.js

# In another admin command prompt, start the agent
python lab_agent_updated.py
```

#### **Method 3: PowerShell with Admin Rights**
```powershell
# Open PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
cd "C:\path\to\your\project"

# Start backend
node backend/index.js

# In another admin PowerShell, start agent
python lab_agent_updated.py
```

### **Windows Exam Mode Features with Admin Access**

#### **✅ Internet Blocking (Windows Firewall)**
```cmd
# With admin privileges, the agent can:
netsh advfirewall set allprofiles firewallpolicy blockinbound,blockoutbound
netsh advfirewall set allprofiles state on
```

#### **✅ USB Blocking (Service Control)**
```cmd
# Stop USB storage service
sc stop USBSTOR
sc config USBSTOR start= disabled
```

#### **✅ Task Manager Disabling (Registry)**
```cmd
# Disable Task Manager
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\System" /v DisableTaskMgr /t REG_DWORD /d 1 /f
```

#### **✅ Right-Click Disabling (Registry)**
```cmd
# Disable right-click context menu
reg add "HKCU\Software\Policies\Microsoft\Windows\Explorer" /v NoViewContextMenu /t REG_DWORD /d 1 /f
```

### **Windows Testing Script**
```cmd
# Run the Windows-specific testing script
python fix_exam_mode_windows.py
```

---

## 🐧 **Linux Root Access Setup**

### **Running with Root Privileges**

#### **Method 1: Using sudo**
```bash
# Navigate to project directory
cd /path/to/your/project

# Start backend with sudo (if needed for port binding)
sudo node backend/index.js

# In another terminal, start agent with sudo
sudo python3 lab_agent_updated.py
```

#### **Method 2: Switch to Root User**
```bash
# Switch to root user
sudo su -

# Navigate to project directory
cd /path/to/your/project

# Start backend
node backend/index.js

# In another terminal, start agent
python3 lab_agent_updated.py
```

#### **Method 3: Systemd Service (Recommended for Production)**
```bash
# Create systemd service file
sudo nano /etc/systemd/system/labmonitor-agent.service

# Service file content:
[Unit]
Description=LabMonitor Agent
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/your/project
ExecStart=/usr/bin/python3 lab_agent_updated.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target

# Enable and start service
sudo systemctl enable labmonitor-agent
sudo systemctl start labmonitor-agent
```

### **Linux Exam Mode Features with Root Access**

#### **✅ Internet Blocking (iptables)**
```bash
# Block all outbound connections
iptables -A OUTPUT -j DROP

# Block specific ports
iptables -A OUTPUT -p tcp --dport 80 -j DROP
iptables -A OUTPUT -p tcp --dport 443 -j DROP
```

#### **✅ USB Blocking (Kernel Module)**
```bash
# Unload USB storage module
modprobe -r usb_storage

# Prevent module from loading
echo "blacklist usb_storage" >> /etc/modprobe.d/blacklist.conf
```

#### **✅ Process Blocking (killall)**
```bash
# Kill browser processes
killall firefox
killall chrome
killall chromium
```

#### **✅ Alt+Tab Disabling (xdotool)**
```bash
# Install xdotool
sudo apt-get install xdotool

# Disable Alt+Tab
xdotool keyup Alt
```

### **Linux Testing Script**
```bash
# Run the Linux-specific testing script
sudo python3 fix_exam_mode_linux.py
```

---

## 🔧 **Platform-Specific Features**

### **Windows Features (with Admin Access)**
- ✅ **Internet Blocking** - Windows Firewall rules
- ✅ **USB Blocking** - USB Storage service control
- ✅ **Task Manager Disabling** - Registry modifications
- ✅ **Right-Click Disabling** - Registry modifications
- ✅ **Process Blocking** - Task Manager API
- ✅ **Screenshot Prevention** - System policies

### **Linux Features (with Root Access)**
- ✅ **Internet Blocking** - iptables/ufw rules
- ✅ **USB Blocking** - Kernel module unloading
- ✅ **Process Blocking** - killall commands
- ✅ **Alt+Tab Disabling** - xdotool
- ✅ **Firewall Management** - iptables/ufw
- ✅ **System Service Control** - systemctl

### **macOS Features (with sudo)**
- ⚠️ **Internet Blocking** - pfctl (requires sudo)
- ⚠️ **USB Blocking** - kext unloading (requires sudo)
- ⚠️ **System Preferences** - defaults command
- ⚠️ **Process Control** - kill commands

---

## 🚀 **Deployment with Admin Access**

### **Windows Deployment**
```cmd
# Create batch file for admin deployment
@echo off
echo Starting LabMonitor with Administrative Privileges...
cd /d "%~dp0"
node backend/index.js
```

### **Linux Deployment**
```bash
#!/bin/bash
# Create script for root deployment
echo "Starting LabMonitor with Root Privileges..."
cd "$(dirname "$0")"
python3 lab_agent_updated.py
```

### **Systemd Service (Linux)**
```bash
# Create service file
sudo tee /etc/systemd/system/labmonitor.service > /dev/null <<EOF
[Unit]
Description=LabMonitor System
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/labmonitor
ExecStart=/usr/bin/node backend/index.js
ExecStartPost=/usr/bin/python3 lab_agent_updated.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl enable labmonitor
sudo systemctl start labmonitor
```

---

## 🧪 **Testing with Admin Access**

### **Windows Testing Commands**
```cmd
# Test internet blocking
curl -I http://www.google.com

# Test USB service status
sc query USBSTOR

# Test registry settings
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\System" /v DisableTaskMgr

# Run comprehensive test
python fix_exam_mode_windows.py
```

### **Linux Testing Commands**
```bash
# Test internet connectivity
curl -I http://www.google.com

# Test USB module status
lsmod | grep usb_storage

# Test iptables rules
sudo iptables -L -n

# Test UFW status
sudo ufw status

# Run comprehensive test
sudo python3 fix_exam_mode_linux.py
```

---

## 🔒 **Security Considerations**

### **Windows Security**
- **UAC (User Account Control)** - May prompt for admin access
- **Windows Defender** - May flag registry modifications
- **Group Policy** - May override local settings
- **Antivirus Software** - May block system modifications

### **Linux Security**
- **SELinux** - May block system modifications
- **AppArmor** - May restrict process capabilities
- **Firewall Rules** - May conflict with existing rules
- **System Updates** - May reset modifications

### **Best Practices**
1. **Test in isolated environment first**
2. **Document all system changes**
3. **Create restore points/snapshots**
4. **Monitor system logs for errors**
5. **Have rollback procedures ready**

---

## 📋 **Troubleshooting**

### **Common Windows Issues**
```cmd
# If firewall rules don't apply
netsh advfirewall reset
netsh advfirewall set allprofiles state on

# If USB service won't stop
sc stop USBSTOR /force

# If registry changes don't take effect
gpupdate /force
```

### **Common Linux Issues**
```bash
# If iptables rules don't apply
sudo iptables -F
sudo iptables -X

# If USB module won't unload
sudo rmmod usb_storage

# If processes won't kill
sudo killall -9 firefox chrome chromium
```

### **Permission Issues**
```bash
# Check current user
whoami

# Check effective user ID
id

# Check sudo privileges
sudo -l
```

---

## 📊 **Success Metrics with Admin Access**

### **Expected Results (Windows)**
- ✅ Internet access completely blocked
- ✅ USB storage devices disabled
- ✅ Task Manager disabled
- ✅ Right-click context menu disabled
- ✅ Browser processes terminated

### **Expected Results (Linux)**
- ✅ Internet access completely blocked
- ✅ USB storage module unloaded
- ✅ Browser processes terminated
- ✅ Alt+Tab functionality disabled
- ✅ Firewall rules applied

---

## 🎯 **Next Steps**

1. **Choose your platform** (Windows/Linux)
2. **Run with administrative privileges**
3. **Execute platform-specific testing script**
4. **Verify all features are working**
5. **Deploy to production environment**

**Remember:** Administrative privileges are essential for exam mode features to work properly. Without proper permissions, the blocking features will not function as intended. 