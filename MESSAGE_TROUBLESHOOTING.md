# 🔧 Message Display Troubleshooting Guide

## 🚨 Issue: Messages Not Appearing on Devices

If you're sending messages but they're not appearing on the target devices, follow this troubleshooting guide.

## 🔍 Step-by-Step Troubleshooting

### **Step 1: Test Backend Connection**
```bash
# Run the backend test script
python test_command.py
```

**Expected Output:**
```
✅ Backend is running. Found X devices, Y online
✅ Message sent successfully to Y devices
✅ Found X recent message commands
```

**If Failed:**
- Check if backend is running: `cd backend && npm start`
- Check if MongoDB is running
- Verify backend URL in agent config

### **Step 2: Test Message Display on Device**
```bash
# Run the message display test on the target device
python test_message.py
```

**Expected Output:**
- A popup dialog should appear with the test message
- Console should show success messages

**If Failed:**
- Check OS-specific requirements below

### **Step 3: Check Agent Status**
```bash
# Check if agent is running and connected
# Look for these log messages:
# ✅ "LabMonitor Agent v1.4.0 starting..."
# ✅ "Device registered successfully"
# ✅ "Command polling active"
```

### **Step 4: Check Command Polling**
The agent polls for commands every 5 seconds by default. Check:
- Agent logs for "Command polling" messages
- Backend logs for command requests
- Device status shows as "Online"

## 🖥️ OS-Specific Requirements

### **Windows**
- **Required**: `msg` command (built-in) or `tkinter` (Python)
- **Test**: `msg * "Test message"`
- **Fallback**: Tkinter GUI dialog

### **macOS**
- **Required**: `osascript` (built-in)
- **Test**: `osascript -e 'display dialog "Test" with title "Test" buttons {"OK"}'`
- **Permissions**: May need accessibility permissions

### **Linux**
- **Required**: `zenity` or `notify-send`
- **Install**: `sudo apt-get install zenity` (Ubuntu/Debian)
- **Alternative**: `notify-send "Title" "Message"`

## 🔧 Common Fixes

### **Fix 1: Increase Command Polling Frequency**
Edit `lab_agent_config.json`:
```json
{
  "COMMAND_POLL_INTERVAL": 2
}
```

### **Fix 2: Check Agent Logs**
Look for these messages in agent output:
```
✅ Command received: show_message
✅ Message displayed: "Your message"
✅ Command completed successfully
```

### **Fix 3: Verify Backend Endpoint**
Check if the backend endpoint exists:
```bash
curl -X POST http://127.0.0.1:4000/api/devices/broadcast/send_message \
  -H "Content-Type: application/json" \
  -d '{"message":"Test","title":"Test"}'
```

### **Fix 4: Check Device Registration**
Ensure device is properly registered:
```bash
curl http://127.0.0.1:4000/api/devices
```

## 🐛 Debug Commands

### **Check Agent Status**
```bash
# Look for these in agent logs:
grep -i "command\|message\|poll" agent.log
```

### **Check Backend Logs**
```bash
# Look for command processing:
grep -i "broadcast\|send_message" backend.log
```

### **Test Direct Command**
```bash
# Send command directly to device:
curl -X POST http://127.0.0.1:4000/api/devices/{DEVICE_ID}/commands \
  -H "Content-Type: application/json" \
  -d '{"command":"show_message","params":{"message":"Test","title":"Test"}}'
```

## 🚀 Quick Solutions

### **Solution 1: Restart Agent**
```bash
# Stop agent and restart
pkill -f lab_agent_updated.py
python lab_agent_updated.py
```

### **Solution 2: Restart Backend**
```bash
# Stop and restart backend
cd backend
npm restart
```

### **Solution 3: Check Network**
```bash
# Verify connectivity
ping 127.0.0.1
curl http://127.0.0.1:4000/api/devices
```

### **Solution 4: Update Agent Config**
```json
{
  "COMMAND_POLL_INTERVAL": 1,
  "REPORT_INTERVAL": 30,
  "ENABLE_RESOURCE_PROTECTION": false
}
```

## 📋 Checklist

- [ ] Backend is running on port 4000
- [ ] Agent is connected and shows as "Online"
- [ ] Device is registered in backend
- [ ] Command polling is active (check logs)
- [ ] OS-specific message display tools are available
- [ ] No firewall blocking communication
- [ ] Agent has proper permissions for message display

## 🆘 Still Not Working?

If messages still don't appear:

1. **Check agent logs** for error messages
2. **Test with a simple message** (no special characters)
3. **Try different message display methods** for your OS
4. **Verify network connectivity** between agent and backend
5. **Check system permissions** for message display

## 📞 Support Information

When reporting issues, include:
- Operating system and version
- Agent logs
- Backend logs
- Test script outputs
- Network configuration
- Firewall settings 