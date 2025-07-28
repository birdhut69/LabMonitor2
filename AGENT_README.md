# LabMonitor Agent v2.0 - Enhanced Monitoring & Control Agent

## Overview

LabMonitor Agent v2.0 is a comprehensive monitoring and control solution designed for educational institutions, computer labs, and enterprise environments. This enhanced version provides real-time system monitoring, remote control capabilities, security auditing, and exam mode functionality.

## 🚀 Key Features

### Core Monitoring
- **Real-time System Metrics**: CPU, memory, disk usage, network activity
- **Process Monitoring**: Track running processes, resource usage, suspicious activities
- **Performance Tracking**: Historical metrics with configurable thresholds
- **Network Monitoring**: Connection tracking, bandwidth usage

### Security & Control
- **Security Auditing**: Comprehensive security scans and threat detection
- **Website Blocking**: Dynamic hosts file modification with DNS cache flushing
- **Process Blocking**: Real-time process termination and prevention
- **USB Device Control**: Disable/enable USB storage devices
- **Printing Control**: Disable/enable printing services

### Exam Mode
- **Internet Blocking**: Complete or selective internet access control
- **Application Restrictions**: Block specific applications during exams
- **Screen Locking**: Prevent unauthorized access during exams
- **Task Manager Control**: Disable system management tools
- **Screenshot Prevention**: Block screen capture tools

### Remote Control
- **Screen Locking**: Remote screen lock across all platforms
- **System Control**: Remote shutdown, restart, and power management
- **Message Broadcasting**: Send notifications to users
- **Screen Sharing**: Initiate and control screen sharing sessions

### Advanced Features
- **Auto-updates**: Self-updating agent capability
- **Data Backup/Restore**: Automated backup and restoration
- **Multi-platform Support**: Windows, macOS, and Linux
- **Service Integration**: Systemd, launchd, and Windows services
- **Logging & Analytics**: Comprehensive logging with rotation

## 📋 System Requirements

### Minimum Requirements
- **Python**: 3.7 or higher
- **RAM**: 512MB available
- **Storage**: 100MB free space
- **Network**: Internet connectivity for server communication

### Supported Operating Systems
- **Windows**: 10, 11, Server 2016+
- **macOS**: 10.14 (Mojave) or higher
- **Linux**: Ubuntu 18.04+, CentOS 7+, Debian 9+

### Dependencies
- `psutil` >= 5.9.0 (System monitoring)
- `requests` >= 2.28.0 (HTTP communication)
- `urllib3` >= 1.26.0 (HTTP client)

## 🛠️ Installation

### Quick Installation

#### Linux/macOS
```bash
# Download and run installation script
chmod +x install_agent.sh
./install_agent.sh
```

#### Windows
```cmd
# Run installation batch file
install_agent.bat
```

### Manual Installation

1. **Install Python Dependencies**
   ```bash
   pip3 install psutil requests urllib3
   ```

2. **Download Agent Files**
   - `lab_agent_v2.py` - Main agent script
   - `agent_config.json` - Configuration file
   - `requirements.txt` - Python dependencies

3. **Configure Agent**
   ```bash
   # Edit configuration file
   nano agent_config.json
   ```

4. **Make Executable** (Linux/macOS)
   ```bash
   chmod +x lab_agent_v2.py
   ```

## ⚙️ Configuration

### Basic Configuration

Edit `agent_config.json` to customize agent behavior:

```json
{
  "server": {
    "heartbeat_interval": 10,
    "metrics_interval": 30,
    "timeout": 15
  },
  "monitoring": {
    "enable_security_audit": true,
    "enable_performance_tracking": true
  },
  "security": {
    "allowed_commands": ["lock", "shutdown", "restart"]
  }
}
```

### Environment Variables

Set these environment variables for dynamic configuration:

```bash
export SERVER_URL="http://your-server:4000"
export DEVICE_NAME="PC-01"
export LAB_NAME="Computer-Lab-1"
```

## 🚀 Usage

### Basic Usage

```bash
# Start agent with command line arguments
python3 lab_agent_v2.py <server_url> <device_name> <lab_name>

# Example
python3 lab_agent_v2.py http://localhost:4000 PC-01 Computer-Lab-1
```

### Using Startup Scripts

#### Linux/macOS
```bash
./start_agent.sh
```

#### Windows
```cmd
start_agent.bat
```

### Service Installation

#### Linux (systemd)
```bash
# Install as system service
sudo systemctl enable labmonitor-agent
sudo systemctl start labmonitor-agent
```

#### macOS (launchd)
```bash
# Load service
launchctl load ~/Library/LaunchAgents/com.labmonitor.agent.plist
```

#### Windows (Service)
```cmd
# Run as Administrator
install_service.bat
```

## 📊 Monitoring Features

### System Metrics

The agent collects comprehensive system metrics:

- **CPU Usage**: Real-time CPU utilization with per-process breakdown
- **Memory Usage**: RAM usage, available memory, swap usage
- **Disk Usage**: Storage utilization, free space, I/O statistics
- **Network Activity**: Bytes sent/received, connection count
- **Process Information**: Running processes, resource usage
- **Battery Status**: Battery level, power status (laptops)
- **System Uptime**: System and agent uptime tracking

### Performance Thresholds

Configure warning and critical thresholds:

```json
{
  "performance": {
    "cpu_threshold_warning": 80,
    "cpu_threshold_critical": 95,
    "memory_threshold_warning": 85,
    "memory_threshold_critical": 95
  }
}
```

### Security Auditing

Comprehensive security monitoring:

- **Suspicious Process Detection**: Scan for malicious processes
- **USB Device Monitoring**: Track connected USB devices
- **Network Connection Analysis**: Monitor network connections
- **Open Port Scanning**: Detect open network ports
- **Exam Mode Compliance**: Verify exam mode restrictions

## 🔒 Security Features

### Website Blocking

Block access to specific websites:

```python
# Block social media sites
blocked_sites = ["facebook.com", "twitter.com", "instagram.com"]
```

### Process Blocking

Prevent specific applications from running:

```python
# Block gaming applications
blocked_processes = ["steam.exe", "discord.exe", "chrome.exe"]
```

### Exam Mode

Comprehensive exam environment control:

```json
{
  "exam_mode": {
    "block_internet": true,
    "disable_printing": true,
    "disable_usb": true,
    "lock_screens": false,
    "disable_task_manager": true
  }
}
```

## 🎯 Remote Control Commands

### Available Commands

| Command | Description | Parameters |
|---------|-------------|------------|
| `lock` | Lock computer screen | None |
| `shutdown` | Shutdown system | None |
| `restart` | Restart system | None |
| `block_websites` | Block specific websites | `blocklist: [string]` |
| `block_processes` | Block specific processes | `proc_list: [string]` |
| `show_message` | Display message to user | `message: string` |
| `start_exam_mode` | Enable exam mode | `examName: string, settings: object` |
| `stop_exam_mode` | Disable exam mode | None |
| `security_audit` | Perform security scan | None |
| `update_agent` | Update agent software | `update_url: string` |
| `backup_data` | Backup agent data | `backup_path: string` |
| `restore_data` | Restore agent data | `backup_path: string` |

### Command Examples

```bash
# Lock all computers in lab
curl -X POST http://localhost:4000/api/devices/broadcast \
  -H "Content-Type: application/json" \
  -d '{"command": "lock"}'

# Start exam mode
curl -X POST http://localhost:4000/api/devices/exam-mode/start \
  -H "Content-Type: application/json" \
  -d '{
    "examName": "Final Exam",
    "deviceIds": ["device_id_1", "device_id_2"],
    "settings": {
      "block_internet": true,
      "disable_printing": true
    }
  }'

# Block specific websites
curl -X POST http://localhost:4000/api/devices/broadcast \
  -H "Content-Type: application/json" \
  -d '{
    "command": "block_websites",
    "params": {
      "blocklist": ["facebook.com", "youtube.com"]
    }
  }'
```

## 📝 Logging & Troubleshooting

### Log Files

- **Main Log**: `logs/lab_agent.log`
- **Rotated Logs**: `logs/lab_agent.log.1`, `logs/lab_agent.log.2`, etc.
- **Console Output**: Real-time console logging
- **Error Logs**: `logs/agent.err` (service mode)

### Log Levels

Configure logging verbosity:

```json
{
  "logging": {
    "log_level": "INFO",
    "max_log_size": 10485760,
    "backup_count": 5
  }
}
```

### Common Issues

#### Connection Issues
```bash
# Check server connectivity
curl http://your-server:4000/api/health

# Verify network configuration
ping your-server
```

#### Permission Issues
```bash
# Linux/macOS: Check file permissions
ls -la lab_agent_v2.py
chmod +x lab_agent_v2.py

# Windows: Run as Administrator
# Right-click -> Run as Administrator
```

#### Python Issues
```bash
# Check Python version
python3 --version

# Verify dependencies
python3 -c "import psutil, requests, urllib3; print('OK')"
```

## 🔧 Advanced Configuration

### Custom Commands

Add custom commands to the allowed list:

```json
{
  "security": {
    "allowed_commands": [
      "lock",
      "shutdown",
      "custom_command"
    ]
  }
}
```

### Proxy Configuration

Configure proxy settings for restricted networks:

```json
{
  "advanced": {
    "enable_proxy": true,
    "proxy_url": "http://proxy.company.com:8080"
  }
}
```

### SSL Configuration

Handle self-signed certificates:

```json
{
  "advanced": {
    "enable_ssl_verification": false
  }
}
```

## 📈 Performance Optimization

### Resource Usage

Typical resource consumption:
- **CPU**: < 1% (idle), 2-5% (active monitoring)
- **Memory**: 50-100MB
- **Network**: 1-5KB per heartbeat (10-second intervals)
- **Disk**: < 10MB for logs and configuration

### Optimization Tips

1. **Adjust Intervals**: Increase heartbeat interval for reduced network usage
2. **Limit Metrics**: Disable unnecessary monitoring features
3. **Log Rotation**: Configure appropriate log retention
4. **Process Filtering**: Limit process monitoring to essential applications

## 🔄 Updates & Maintenance

### Auto-updates

Enable automatic agent updates:

```bash
# Trigger agent update
curl -X POST http://localhost:4000/api/devices/broadcast \
  -H "Content-Type: application/json" \
  -d '{
    "command": "update_agent",
    "params": {
      "update_url": "https://your-server.com/agent/latest.py"
    }
  }'
```

### Backup & Restore

Automated data backup:

```bash
# Create backup
curl -X POST http://localhost:4000/api/devices/broadcast \
  -H "Content-Type: application/json" \
  -d '{
    "command": "backup_data",
    "params": {
      "backup_path": "backup_$(date +%Y%m%d).zip"
    }
  }'
```

## 🛡️ Security Considerations

### Network Security
- Use HTTPS for server communication
- Implement proper firewall rules
- Use VPN for remote access

### Access Control
- Implement proper authentication
- Use role-based access control
- Audit all administrative actions

### Data Protection
- Encrypt sensitive configuration data
- Implement secure logging practices
- Regular security audits

## 📞 Support & Documentation

### Getting Help

1. **Check Logs**: Review `logs/lab_agent.log` for error messages
2. **Test Connectivity**: Verify server and network connectivity
3. **Review Configuration**: Check `agent_config.json` for misconfigurations
4. **Update Dependencies**: Ensure all Python packages are up to date

### Useful Commands

```bash
# Check agent status
ps aux | grep lab_agent

# View recent logs
tail -f logs/lab_agent.log

# Test agent functionality
python3 lab_agent_v2.py --help

# Check system resources
python3 -c "import psutil; print(f'CPU: {psutil.cpu_percent()}%, Memory: {psutil.virtual_memory().percent}%')"
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Contact

For support and questions:
- **Email**: support@labmonitor.com
- **Documentation**: https://docs.labmonitor.com
- **Issues**: https://github.com/labmonitor/agent/issues

---

**LabMonitor Agent v2.0** - Enhanced monitoring and control for modern computer labs. 