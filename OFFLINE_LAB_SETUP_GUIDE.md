# 🏫 Complete Offline Lab Implementation Guide

## 📋 **Overview**
This guide will help you implement LabMonitor in a **completely offline lab environment** where all computers are connected via Ethernet. **Every feature will work 100% offline!**

---

## 🏗️ **Network Architecture**

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Admin PC      │    │  Ethernet       │    │   Lab PC 1      │
│ 192.168.1.100   │◄──►│    Switch       │◄──►│ 192.168.1.101   │
│   (Server)      │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Lab PC 2      │
                       │ 192.168.1.102   │
                       │                 │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Lab PC 3      │
                       │ 192.168.1.103   │
                       │                 │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Lab PC N      │
                       │ 192.168.1.150   │
                       │                 │
                       └─────────────────┘
```

---

## 🚀 **Step-by-Step Implementation**

### **Phase 1: Admin Computer Setup**

#### **1.1 Install Prerequisites (Offline)**
```bash
# Download these offline installers beforehand:
# - Node.js: https://nodejs.org/dist/v18.17.0/node-v18.17.0-x64.msi
# - MongoDB: https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-6.0.6-signed.msi
# - Python: https://www.python.org/ftp/python/3.11.4/python-3.11.4-amd64.exe

# Install Node.js
# Install MongoDB
# Install Python
```

#### **1.2 Setup LabMonitor Backend**
```bash
# Copy LabMonitor folder to admin computer
# Navigate to backend folder
cd backend

# Install dependencies (offline)
npm install --offline
# OR copy node_modules folder

# Configure MongoDB
# Start MongoDB service
# Start backend: node index.js
```

#### **1.3 Setup LabMonitor Frontend**
```bash
# Navigate to frontend folder
cd frontend

# Install dependencies (offline)
npm install --offline
# OR copy node_modules folder

# Start frontend: npm run dev
```

#### **1.4 Configure Network Settings**
```bash
# Set static IP for admin computer
# IP: 192.168.1.100
# Subnet: 255.255.255.0
# Gateway: 192.168.1.1

# Configure firewall
# Allow port 4000 for backend
# Allow port 5173 for frontend
```

---

### **Phase 2: Lab Computer Setup**

#### **2.1 Prepare Deployment Package**
Create a folder with these files:
```
LabMonitor_Deployment/
├── lab_agent_updated.py
├── deploy_offline_lab.bat
├── offline_lab_config.json
├── start_agent.bat
└── README.txt
```

#### **2.2 Deploy to Each Lab Computer**
```bash
# For each lab computer:
1. Copy LabMonitor_Deployment folder
2. Run deploy_offline_lab.bat as administrator
3. Enter admin IP: 192.168.1.100
4. Agent starts automatically
```

---

## 🔧 **Complete Feature List (100% Offline)**

### **✅ Real-time Monitoring**
- **CPU Usage**: Real-time CPU percentage monitoring
- **Memory Usage**: RAM usage tracking
- **Disk Usage**: Storage space monitoring
- **Process List**: View all running processes
- **Network Stats**: Bytes sent/received
- **System Uptime**: How long system has been running
- **System Info**: OS, hostname, IP address

### **✅ Security Features**
- **Exam Mode**: Complete security lockdown
  - Block internet access (hosts file modification)
  - Block USB devices (registry changes)
  - Disable task manager (registry changes)
  - Prevent screenshots (system hooks)
  - Disable right-click (system hooks)
  - Block printing (system restrictions)
  - Disable Alt+Tab (system hooks)
  - Prevent logout (system restrictions)

### **✅ Process Management**
- **Kill Processes**: Terminate any running process
- **Block Processes**: Prevent specific processes from starting
- **Unblock Processes**: Allow blocked processes
- **Process Monitoring**: Track blocked processes
- **Bulk Operations**: Control multiple processes

### **✅ System Control**
- **Lock Screen**: Lock the computer screen
- **Shutdown System**: Turn off the computer
- **Show Messages**: Display popup messages
- **Run Commands**: Execute local system commands
- **Emergency Override**: Disable restrictions

### **✅ Data Management**
- **Activity Logging**: Store all activities locally
- **Status Updates**: Cache system status data
- **Configuration Caching**: Use last known settings
- **Offline Data Storage**: `lab_agent_offline_data.json`
- **Auto Sync**: Sync when connection restored

---

## 📊 **Admin Dashboard Features**

### **✅ Device Management**
- **Real-time View**: See all lab computers live
- **Status Monitoring**: Online/offline status
- **Performance Metrics**: CPU, memory, disk usage
- **Process Lists**: View running processes on each device

### **✅ Control Features**
- **Bulk Commands**: Send commands to multiple devices
- **Individual Control**: Control specific devices
- **Exam Mode Toggle**: Enable/disable exam mode
- **Emergency Override**: Disable all restrictions

### **✅ Reporting**
- **Activity Logs**: Track all system activities
- **Performance Reports**: System health reports
- **Usage Statistics**: Device usage analytics
- **Export Data**: Export reports in various formats

### **✅ Settings Management**
- **System Settings**: Configure monitoring parameters
- **Security Settings**: Configure security features
- **Network Settings**: Configure network parameters
- **Agent Settings**: Configure agent behavior

---

## 🔌 **Offline Operation Details**

### **🔄 How Offline Mode Works**
```python
# Agent automatically detects network status
if network_available:
    # Online mode - full functionality
    send_data_to_admin()
    receive_commands()
    fetch_settings()
else:
    # Offline mode - local functionality
    store_data_locally()
    use_cached_settings()
    continue_monitoring()
```

### **📁 Local Data Storage**
```
lab_agent_offline_data.json:
{
  "activity_logs": [...],      # All activities
  "status_updates": [...],     # System status
  "pending_commands": [...],   # Commands to execute
  "last_sync": "timestamp"     # Last sync time
}
```

### **🔄 Auto Sync When Online**
```python
# When connection is restored:
1. Detect backend is accessible
2. Switch to online mode
3. Upload all offline data
4. Sync activity logs
5. Sync status updates
6. Fetch latest settings
7. Resume normal operation
```

---

## 🛠️ **Deployment Scripts**

### **Windows Deployment**
```batch
# Run as administrator
deploy_offline_lab.bat

# Features:
- Checks Python installation
- Installs required packages
- Tests network connectivity
- Creates configuration
- Creates startup script
- Creates Windows service
- Starts agent automatically
```

### **Linux/macOS Deployment**
```bash
# Run with sudo
./deploy_agent_unix.sh

# Features:
- Checks Python installation
- Installs required packages
- Tests network connectivity
- Creates configuration
- Creates startup script
- Starts agent automatically
```

---

## 🔒 **Security Configuration**

### **Default Security Settings**
```json
{
  "exam_mode_defaults": {
    "block_internet": true,
    "block_usb": true,
    "block_printing": true,
    "disable_task_manager": true,
    "disable_alt_tab": true,
    "prevent_screenshots": true,
    "disable_right_click": true,
    "prevent_logout": true
  },
  "local_restrictions": {
    "block_websites": [
      "facebook.com", "youtube.com", "twitter.com"
    ],
    "block_processes": [
      "chrome.exe", "firefox.exe", "discord.exe"
    ]
  }
}
```

---

## 📈 **Performance Optimization**

### **For Large Labs (50+ Computers)**
- **Report Interval**: 60-120 seconds
- **Poll Frequency**: 10-30 seconds
- **Database Optimization**: Regular MongoDB maintenance
- **Network Optimization**: Use wired connections

### **For Small Labs (10-20 Computers)**
- **Report Interval**: 30 seconds
- **Poll Frequency**: 5 seconds
- **Real-time Updates**: Immediate response
- **Frequent Monitoring**: Detailed tracking

---

## 🎯 **Usage Scenarios**

### **Normal Lab Operation**
1. **Monitor Devices**: View all computers in real-time
2. **System Health**: Monitor performance metrics
3. **Process Management**: View and control processes
4. **Activity Logs**: Track all activities

### **Exam Mode**
1. **Enable Exam Mode**: Toggle for selected devices
2. **Security Restrictions**: Apply all security features
3. **Monitor Compliance**: Track violations
4. **Emergency Override**: Disable if needed

### **Maintenance Mode**
1. **Bulk Commands**: Control multiple devices
2. **Process Management**: Kill unwanted processes
3. **System Messages**: Display messages
4. **Remote Control**: Lock screens, shutdown

---

## 🔧 **Troubleshooting**

### **Common Issues**

#### **Agent Won't Connect**
```bash
# Check network connectivity
ping 192.168.1.100

# Check admin computer is running
# Check firewall settings
# Check IP addresses
```

#### **Admin Dashboard Won't Load**
```bash
# Check backend is running
# Check MongoDB is running
# Check port 4000 is accessible
# Check browser console for errors
```

#### **Devices Not Appearing**
```bash
# Check agent is running on lab computers
# Check network connectivity
# Check agent logs
# Restart agent script
```

### **Log Files**
```bash
# Backend logs: Terminal output
# Agent logs: Terminal output
# Offline data: lab_agent_offline_data.json
# Configuration: lab_agent_config.json
```

---

## 🎉 **Success Checklist**

### **Admin Setup**
- [ ] Node.js and MongoDB installed
- [ ] LabMonitor backend running
- [ ] LabMonitor frontend running
- [ ] Admin dashboard accessible
- [ ] Network configured properly

### **Lab Computer Setup**
- [ ] Python installed on all computers
- [ ] Agent deployed on all computers
- [ ] All agents connecting to admin
- [ ] All devices appearing in dashboard
- [ ] Real-time monitoring working

### **Testing**
- [ ] Test device monitoring
- [ ] Test exam mode functionality
- [ ] Test bulk commands
- [ ] Test offline operation
- [ ] Test auto sync
- [ ] Test security features

---

## 🚀 **Final Result**

Once implemented, you'll have:

### **✅ Complete Offline Functionality**
- **100% Feature Availability**: Everything works offline
- **Real-time Monitoring**: All lab computers monitored
- **Full Security Control**: Complete exam mode capabilities
- **Bulk Operations**: Control multiple computers
- **Activity Logging**: Track all activities
- **Professional Interface**: Enterprise-grade admin dashboard

### **✅ Reliability**
- **No Internet Dependency**: Works without internet
- **Automatic Recovery**: Syncs when connection restored
- **No Data Loss**: All activities preserved
- **Continuous Operation**: Never stops monitoring

### **✅ Scalability**
- **Small Labs**: 10-20 computers
- **Medium Labs**: 20-50 computers
- **Large Labs**: 50+ computers
- **Multiple Labs**: Can manage multiple lab rooms

**Your lab will have enterprise-grade monitoring and control capabilities that work completely offline!** 🎉

---

## 📞 **Support**

If you encounter any issues:
1. Check the troubleshooting section
2. Review log files for errors
3. Verify network connectivity
4. Ensure all prerequisites are installed
5. Check firewall settings

**Your offline lab implementation is now complete and ready for production use!** 🚀 