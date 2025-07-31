# 🚀 Quick Deployment Guide - LabMonitor Agent

## **Complete Lab Deployment in 4 Simple Steps**

---

## 📋 **Prerequisites**

### **Admin Computer Setup:**
- ✅ Backend server running on port 4000
- ✅ Static IP address configured
- ✅ SSH access to all lab devices
- ✅ Network connectivity to all devices

### **Lab Devices Requirements:**
- ✅ Python 3.7+ installed
- ✅ SSH access enabled
- ✅ Network connectivity to admin computer
- ✅ Administrative privileges

---

## 🎯 **Step 1: Prepare Deployment Configuration**

### **1.1 Edit Configuration File**
```bash
# Edit the deployment configuration
nano lab_deployment_config.json
```

### **1.2 Update Key Settings**
```json
{
  "admin_ip": "YOUR_ADMIN_IP",           // Your admin computer IP
  "admin_port": "4000",                  // Backend port
  "lab_name": "Your Lab Name",           // Lab name
  "ssh_user": "your_username",           // SSH username for lab devices
  "devices": [
    {
      "ip": "192.168.1.101",
      "hostname": "PC-01",
      "os": "linux"
    }
    // Add all your lab devices here
  ]
}
```

### **1.3 Verify Configuration**
```bash
# Test configuration syntax
jq '.' lab_deployment_config.json
```

---

## 🚀 **Step 2: Run Complete Deployment**

### **2.1 Execute Deployment Script**
```bash
# Make script executable (if not already)
chmod +x deploy_lab_complete.sh

# Run the deployment
./deploy_lab_complete.sh
```

### **2.2 What the Script Does:**
- ✅ Checks prerequisites and dependencies
- ✅ Creates deployment packages for each OS
- ✅ Deploys agent to all configured devices
- ✅ Installs agent as system service
- ✅ Verifies deployment success
- ✅ Creates monitoring script

### **2.3 Expected Output:**
```
========================================
   LabMonitor - Complete Lab Deployment
========================================

[HEADER] Deployment Configuration
Admin IP: 192.168.1.100
Admin Port: 4000
Lab Name: Computer Science Lab
Device Count: 20

[STEP] Checking prerequisites...
[SUCCESS] Prerequisites check completed

[STEP] Creating deployment package...
[SUCCESS] Deployment package created: labmonitor_deployment_20241231_143022

[STEP] Deploying to lab devices...
[INFO] Deploying to CS-PC-01 (192.168.1.101) - linux
[SUCCESS] Deployed to CS-PC-01
...

[HEADER] Deployment Summary
Total devices: 20
Successful deployments: 20
Failed deployments: 0
Success rate: 100%

[STEP] Verifying deployment...
[SUCCESS] Found 20 devices registered
[SUCCESS] CS-PC-01 is online
...

[HEADER] Deployment Complete!
```

---

## 📊 **Step 3: Verify Deployment**

### **3.1 Check Device Status**
```bash
# Run the monitoring script
./monitor_lab.sh
```

### **3.2 Expected Output:**
```
========================================
   LabMonitor - Lab Status Monitor
========================================

Total devices: 20

[ONLINE] CS-PC-01 (192.168.1.101)
[ONLINE] CS-PC-02 (192.168.1.102)
[ONLINE] CS-PC-03 (192.168.1.103)
...

Online: 20/20 (100%)
```

### **3.3 Access Admin Console**
- **URL:** `http://YOUR_ADMIN_IP:4000`
- **Features:** Dashboard, device monitoring, settings, logs

---

## 🔧 **Step 4: Post-Deployment Configuration**

### **4.1 Configure Settings**
1. **Access Settings Page** in admin console
2. **Configure Lab Settings:**
   - Lab name and description
   - Notification settings
   - Security policies
   - Network configuration

### **4.2 Test Features**
1. **Device Monitoring:**
   - Check real-time system metrics
   - Verify device status updates

2. **Control Features:**
   - Test website blocking
   - Test process blocking
   - Test screenshot capture
   - Test message sending
   - Test View Screen feature

3. **Security Features:**
   - Test exam mode
   - Verify agent protection
   - Check offline functionality

---

## 🛡️ **Agent Protection & Auto-Startup**

### **Linux/macOS (Systemd Service)**
```bash
# Check service status
sudo systemctl status labmonitor-agent

# Enable auto-startup
sudo systemctl enable labmonitor-agent

# View logs
sudo journalctl -u labmonitor-agent -f
```

### **Windows (Windows Service)**
```cmd
# Check service status
sc query LabMonitorAgent

# Start service
sc start LabMonitorAgent

# View logs
eventvwr.msc
```

### **Agent Self-Protection**
- ✅ **Auto-restart** on failure
- ✅ **Process monitoring** and recovery
- ✅ **File integrity** checking
- ✅ **Anti-tampering** measures

---

## 📈 **Monitoring & Maintenance**

### **Daily Monitoring**
```bash
# Quick status check
./monitor_lab.sh

# Detailed status via admin console
curl http://YOUR_ADMIN_IP:4000/api/devices
```

### **Weekly Maintenance**
```bash
# Check agent logs
sudo journalctl -u labmonitor-agent --since "1 week ago"

# Update agent software (if needed)
# The agent supports auto-updates
```

### **Monthly Tasks**
- Review performance metrics
- Check for any failed devices
- Update agent configurations
- Backup admin console data

---

## 🚨 **Troubleshooting**

### **Common Issues & Solutions**

#### **Agent Won't Start**
```bash
# Check service status
sudo systemctl status labmonitor-agent

# Check logs
sudo journalctl -u labmonitor-agent -f

# Manual start test
python3 lab_agent_updated.py
```

#### **Network Connectivity Issues**
```bash
# Test backend connectivity
curl http://YOUR_ADMIN_IP:4000/api/health

# Check firewall
sudo ufw status
sudo ufw allow 4000
```

#### **Permission Issues**
```bash
# Fix file permissions
sudo chown -R root:root /opt/labmonitor
sudo chmod +x /opt/labmonitor/lab_agent_updated.py
```

#### **Device Not Registering**
```bash
# Check agent configuration
cat /opt/labmonitor/lab_agent_config.json

# Test network connectivity
ping YOUR_ADMIN_IP

# Check agent logs
tail -f /var/log/labmonitor-agent.log
```

---

## 🎯 **Success Criteria**

### **Deployment Success:**
- ✅ **100%** of devices successfully deployed
- ✅ **100%** of devices registered with admin console
- ✅ **100%** of devices online and reporting

### **Operational Success:**
- ✅ **99.9%** uptime for all agents
- ✅ **< 1%** CPU usage per agent
- ✅ **< 50MB** RAM usage per agent
- ✅ **< 0.1%** error rate

### **Feature Success:**
- ✅ All monitoring features working
- ✅ All control features working
- ✅ All security features working
- ✅ View Screen feature working
- ✅ Offline functionality working

---

## 📞 **Support & Next Steps**

### **Immediate Actions:**
1. ✅ **Verify all devices are online**
2. ✅ **Test all monitoring features**
3. ✅ **Configure lab settings**
4. ✅ **Train lab administrators**

### **Long-term Maintenance:**
1. **Weekly:** Monitor agent status and logs
2. **Monthly:** Review performance and update configurations
3. **Quarterly:** Update agent software and review security
4. **Annually:** Full system audit and optimization

### **Emergency Procedures:**
- **Agent failure:** Automatic restart via service manager
- **Network issues:** Fallback to offline mode
- **Security breach:** Immediate agent shutdown and investigation

---

## 🎉 **Congratulations!**

Your **LabMonitor system** is now fully deployed and operational! 

**Key Benefits Achieved:**
- 🏫 **Complete lab monitoring** across all devices
- 🔒 **Enhanced security** with website/process blocking
- 📊 **Real-time monitoring** with system metrics
- 👁️ **Screen viewing** capabilities
- 🛡️ **Agent protection** and auto-startup
- 📱 **Centralized management** from admin console

**Your lab is now equipped with industry-level monitoring and control capabilities!**

---

*For additional support or questions, refer to the complete documentation in `LAB_DEPLOYMENT_STRATEGY.md`* 