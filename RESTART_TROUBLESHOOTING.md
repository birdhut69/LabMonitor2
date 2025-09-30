# 🚨 LabMonitor Restart Troubleshooting Guide

## Immediate Actions (Do These First)

### 1. **Emergency Stop** ⚡
```bash
python3 emergency_stop.py
```
This immediately stops all LabMonitor processes to prevent further restarts.

### 2. **Check System Load**
```bash
top -l 1 | head -5
```
- If Load Average > 10: System is overloaded
- If Load Average > 20: Critical overload (restart risk)

### 3. **Close Resource-Intensive Applications**
- Close Cursor/VS Code if not needed
- Close browser tabs
- Close any development servers
- Close Docker containers
- Close virtual machines

## Root Causes of Restarts

### 🔥 **High CPU Usage**
- **Cause**: LabMonitor agent consuming too much CPU
- **Symptoms**: System becomes unresponsive, fans running loudly
- **Solution**: Use conservative configuration settings

### 💾 **Memory Exhaustion**
- **Cause**: Agent using too much RAM, system running out of memory
- **Symptoms**: Applications crash, system becomes slow
- **Solution**: Reduce memory usage, close unnecessary apps

### 🌡️ **Overheating**
- **Cause**: High CPU usage causing thermal throttling
- **Symptoms**: Laptop gets hot, performance drops, eventual shutdown
- **Solution**: Improve ventilation, reduce CPU load

### ⚡ **Power Management Issues**
- **Cause**: Agent processes preventing proper power management
- **Symptoms**: Battery drains quickly, unexpected shutdowns
- **Solution**: Use power-efficient settings

## Safe Configuration

### Updated `lab_agent_config.json`
```json
{
  "REPORT_INTERVAL": 30000,
  "COMMAND_POLL_INTERVAL": 30000,
  "SCREEN_VIEWING_INTERVAL": 60000,
  "EXAM_MONITORING_INTERVAL": 60000,
  "MAX_CPU_PERCENT": 70,
  "MAX_MEMORY_PERCENT": 80,
  "ENABLE_RESOURCE_PROTECTION": true,
  "ENABLE_SCREEN_VIEWING": false,
  "ENABLE_EXAM_MODE": false,
  "ENABLE_PROCESS_MONITORING": false
}
```

## Safe Startup Process

### 1. **Use Safe Startup Script**
```bash
python3 start_safe.py
```
This script checks system health before starting the agent.

### 2. **Monitor System Resources**
```bash
# Check CPU and memory
top -l 1

# Check load average
uptime

# Check temperature (if available)
sudo powermetrics --samplers smc -n 1
```

### 3. **Stop if Overloaded**
```bash
python3 emergency_stop.py
```

## Prevention Measures

### 🔧 **System Optimization**
1. **Close unnecessary applications** before starting LabMonitor
2. **Restart your computer** if it's been running for days
3. **Check for updates** - outdated software can cause issues
4. **Monitor temperature** - keep laptop well-ventilated

### ⚙️ **LabMonitor Settings**
1. **Use conservative intervals** (30+ seconds between operations)
2. **Disable heavy features** when not needed:
   - Screen viewing
   - Exam mode
   - Process monitoring
   - Screenshots
3. **Enable resource protection** to automatically throttle operations

### 🛡️ **Monitoring Tools**
1. **System Monitor**: `python3 system_monitor.py`
2. **Safe Startup**: `python3 start_safe.py`
3. **Emergency Stop**: `python3 emergency_stop.py`

## Recovery Steps

### If Your Laptop Restarts:

1. **Wait for system to boot** completely
2. **Don't start LabMonitor immediately**
3. **Check system resources**:
   ```bash
   top -l 1 | head -5
   ```
4. **Wait for load to normalize** (Load Average < 3.0)
5. **Use safe startup**:
   ```bash
   python3 start_safe.py
   ```

### If System is Still Stressed:

1. **Restart your computer**
2. **Wait 5-10 minutes** after boot
3. **Close all unnecessary applications**
4. **Check system health**:
   ```bash
   python3 system_monitor.py
   ```
5. **Start with minimal features**:
   ```bash
   python3 start_safe.py
   ```

## Emergency Procedures

### 🚨 **Immediate Stop**
```bash
python3 emergency_stop.py
```

### 🔄 **Force Restart**
If system becomes unresponsive:
1. Hold `Cmd + Option + Esc`
2. Force quit applications
3. If still unresponsive, force restart with power button

### 📞 **Get Help**
If restarts continue:
1. Check system logs: `Console.app` → System Reports
2. Note the time of restarts
3. Contact support with logs

## Quick Commands Reference

| Command | Purpose |
|---------|---------|
| `python3 emergency_stop.py` | Stop all LabMonitor processes |
| `python3 start_safe.py` | Start agent with safety checks |
| `python3 system_monitor.py` | Check system health |
| `top -l 1` | Quick system status |
| `uptime` | Load average check |

## Warning Signs

⚠️ **Stop LabMonitor immediately if you see:**
- Load Average > 10
- CPU Usage > 90%
- Memory Usage > 95%
- Laptop getting very hot
- System becoming unresponsive
- Applications crashing

## Success Indicators

✅ **Safe to run LabMonitor when:**
- Load Average < 3.0
- CPU Usage < 70%
- Memory Usage < 80%
- System temperature normal
- No other heavy applications running

---

**Remember**: It's better to run LabMonitor with minimal features than to risk system restarts. Start with basic monitoring and gradually enable features as needed. 