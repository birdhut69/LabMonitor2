# 🏫 College Lab Deployment Guide - LabMonitor

## 📋 **Overview**
This guide will help you implement LabMonitor in your college lab environment. The system works both online and offline, making it perfect for educational institutions.

---

## 🏗️ **System Architecture**

### **Server Setup (Admin Computer)**
- **Backend**: Node.js server with MongoDB
- **Frontend**: React web application
- **Database**: MongoDB for data storage

### **Client Setup (Lab Computers)**
- **Agent Script**: Python script running on each lab computer
- **Offline Support**: Works without internet connection
- **Cross-platform**: Windows, macOS, Linux

---

## 🚀 **Step-by-Step Deployment**

### **Step 1: Server Setup (Admin Computer)**

#### **1.1 Install Prerequisites**
```bash
# Install Node.js (v16 or higher)
# Download from: https://nodejs.org/

# Install MongoDB
# Download from: https://www.mongodb.com/try/download/community

# Install Git
# Download from: https://git-scm.com/
```

#### **1.2 Clone and Setup LabMonitor**
```bash
# Clone the repository
git clone <your-repo-url>
cd MONITORInG

# Install backend dependencies
cd backend
npm install

# Install frontend dependencies
cd ../frontend
npm install
```

#### **1.3 Configure Backend**
```bash
# Edit backend/index.js
# Change the port if needed (default: 4000)
# Ensure MongoDB is running

# Start MongoDB service
# Windows: Start MongoDB service
# macOS: brew services start mongodb-community
# Linux: sudo systemctl start mongod
```

#### **1.4 Start the Server**
```bash
# Terminal 1: Start Backend
cd backend
node index.js

# Terminal 2: Start Frontend
cd frontend
npm run dev
```

#### **1.5 Access Admin Dashboard**
- Open browser: `http://localhost:5173`
- Default admin credentials will be created automatically
- Configure settings through the admin interface

---

### **Step 2: Client Setup (Lab Computers)**

#### **2.1 Install Python Dependencies**
```bash
# Install Python 3.7+ on each lab computer
# Download from: https://www.python.org/downloads/

# Install required packages
pip install requests psutil
```

#### **2.2 Deploy Agent Script**

**Option A: Manual Deployment**
```bash
# Copy lab_agent_updated.py to each lab computer
# Edit the backend URL in the script:
# backend_url = 'http://YOUR_ADMIN_IP:4000/api'

# Run the agent
python lab_agent_updated.py
```

**Option B: Automated Deployment (Recommended)**
```bash
# Create a deployment script for your lab
# This can be run from a shared network drive

# Example deployment script (deploy.bat for Windows):
@echo off
echo Installing LabMonitor Agent...
python lab_agent_updated.py
pause
```

#### **2.3 Configure Agent Settings**
```bash
# The agent will prompt for backend URL on first run
# Enter: http://YOUR_ADMIN_IP:4000/api
# Example: http://192.168.1.100:4000/api
```

---

### **Step 3: Network Configuration**

#### **3.1 Network Requirements**
- **Admin Computer**: Static IP address (e.g., 192.168.1.100)
- **Lab Computers**: Can have DHCP or static IPs
- **Firewall**: Allow port 4000 for backend communication
- **Network Access**: Lab computers need access to admin computer

#### **3.2 Firewall Configuration**
```bash
# Windows Firewall (Admin Computer)
# Allow incoming connections on port 4000

# Linux Firewall (Admin Computer)
sudo ufw allow 4000

# macOS Firewall (Admin Computer)
# Allow Node.js in System Preferences > Security & Privacy
```

---

## 🔧 **Configuration Options**

### **Admin Dashboard Settings**

#### **System Settings**
- **Auto Refresh**: 5-60 seconds
- **Max Devices**: 1-1000 (set based on lab size)
- **Log Retention**: 30-365 days
- **Backup**: Enable automatic backups

#### **Security Settings**
- **Authentication**: Require login for admin access
- **Session Timeout**: 30-1440 minutes
- **IP Whitelist**: Add admin computer IPs
- **Exam Mode Defaults**: Configure security restrictions

#### **Notification Settings**
- **Email Alerts**: Configure admin email
- **CPU Threshold**: 80-100% (default: 80%)
- **Memory Threshold**: 80-100% (default: 80%)
- **System Alerts**: Enable device offline alerts

#### **Network Settings**
- **Port**: 4000 (default)
- **Host**: 0.0.0.0 (all interfaces)
- **Rate Limit**: 100-1000 requests/min
- **SSL**: Enable for secure connections

#### **Agent Settings**
- **Report Interval**: 30-300 seconds (default: 30s)
- **Poll Interval**: 5-60 seconds (default: 5s)
- **Retry Attempts**: 3-10 (default: 3)
- **Log Level**: INFO/DEBUG/WARNING/ERROR

#### **UI Settings**
- **Theme**: Light/Dark/Auto
- **Language**: English/Spanish/French/German/Chinese/Japanese
- **Timezone**: Configure for your location
- **Date Format**: MM/DD/YYYY or DD/MM/YYYY

---

## 📱 **Usage Scenarios**

### **Normal Lab Operation**
1. **Monitor Devices**: View all lab computers in real-time
2. **System Health**: Monitor CPU, memory, disk usage
3. **Process Management**: View running processes on each device
4. **Activity Logs**: Track all system activities

### **Exam Mode**
1. **Enable Exam Mode**: Toggle exam mode for selected devices
2. **Security Restrictions**: 
   - Block internet access
   - Block USB devices
   - Disable task manager
   - Prevent screenshots
   - Disable right-click
3. **Monitor Compliance**: Track exam mode violations
4. **Emergency Override**: Disable exam mode if needed

### **Maintenance Mode**
1. **Bulk Commands**: Send commands to multiple devices
2. **Process Management**: Kill unwanted processes
3. **System Messages**: Display messages on lab computers
4. **Remote Control**: Lock screens, shutdown devices

---

## 🔌 **Offline Functionality**

### **What Works Offline**
- ✅ **Local Monitoring**: CPU, memory, disk usage
- ✅ **Process Management**: Kill/block processes locally
- ✅ **Activity Logging**: Store logs locally
- ✅ **Basic Security**: Exam mode restrictions
- ✅ **Status Collection**: Collect system metrics

### **What Requires Connection**
- ❌ **Remote Commands**: Can't receive commands from admin
- ❌ **Settings Updates**: Can't fetch new settings
- ❌ **Status Reporting**: Can't send data to dashboard
- ❌ **Centralized Logging**: Can't sync with admin system

### **Offline Data Sync**
- **Automatic Sync**: When connection is restored
- **Local Storage**: Data stored in `lab_agent_offline_data.json`
- **No Data Loss**: All offline activities are preserved

---

## 🛠️ **Troubleshooting**

### **Common Issues**

#### **Agent Won't Connect**
```bash
# Check backend URL
# Verify admin computer IP address
# Test network connectivity: ping ADMIN_IP
# Check firewall settings
```

#### **Backend Won't Start**
```bash
# Check if MongoDB is running
# Verify port 4000 is not in use
# Check Node.js version (v16+)
# Review error logs
```

#### **Frontend Won't Load**
```bash
# Check if backend is running
# Verify port 5173 is accessible
# Check browser console for errors
# Clear browser cache
```

#### **Devices Not Appearing**
```bash
# Check agent is running on lab computers
# Verify network connectivity
# Check agent logs for errors
# Restart agent script
```

### **Log Files**
```bash
# Backend logs: Check terminal output
# Agent logs: Check terminal output
# Offline data: lab_agent_offline_data.json
# Configuration: lab_agent_config.json
```

---

## 📊 **Performance Optimization**

### **For Large Labs (50+ Computers)**
- **Increase Report Interval**: 60-120 seconds
- **Reduce Poll Frequency**: 10-30 seconds
- **Optimize Database**: Regular MongoDB maintenance
- **Network Optimization**: Use wired connections

### **For Small Labs (10-20 Computers)**
- **Default Settings**: Work well for small deployments
- **Real-time Updates**: 30-second intervals
- **Frequent Polling**: 5-second intervals

---

## 🔒 **Security Considerations**

### **Network Security**
- **Firewall**: Restrict access to admin computer
- **VPN**: Use VPN for remote access
- **SSL**: Enable HTTPS for secure communication
- **IP Whitelist**: Restrict admin access to specific IPs

### **Data Security**
- **Encryption**: Enable SSL/TLS
- **Backup**: Regular database backups
- **Access Control**: Strong admin passwords
- **Audit Logs**: Monitor all admin activities

---

## 📈 **Scaling Considerations**

### **Lab Size Recommendations**
- **Small Lab (10-20 computers)**: Single admin computer
- **Medium Lab (20-50 computers)**: Dedicated admin server
- **Large Lab (50+ computers)**: Multiple admin servers

### **Hardware Requirements**
- **Admin Computer**: 4GB RAM, 100GB storage
- **Lab Computers**: 2GB RAM minimum
- **Network**: 100Mbps minimum, 1Gbps recommended

---

## 🎯 **Quick Start Checklist**

### **Admin Setup**
- [ ] Install Node.js and MongoDB
- [ ] Clone and setup LabMonitor
- [ ] Configure network settings
- [ ] Start backend and frontend
- [ ] Access admin dashboard
- [ ] Configure initial settings

### **Lab Computer Setup**
- [ ] Install Python 3.7+
- [ ] Install required packages
- [ ] Deploy agent script
- [ ] Configure backend URL
- [ ] Test connectivity
- [ ] Verify device appears in dashboard

### **Testing**
- [ ] Test device monitoring
- [ ] Test exam mode functionality
- [ ] Test offline operation
- [ ] Test bulk commands
- [ ] Test activity logging
- [ ] Test settings updates

---

## 🎉 **Success!**

Once deployed, you'll have:
- ✅ **Real-time monitoring** of all lab computers
- ✅ **Exam mode** with comprehensive security
- ✅ **Offline functionality** for reliability
- ✅ **Professional admin interface** for easy management
- ✅ **Activity logging** for compliance and auditing
- ✅ **Bulk operations** for efficient lab management

**Your college lab is now equipped with enterprise-grade monitoring and control capabilities!** 🚀 