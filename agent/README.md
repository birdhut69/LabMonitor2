# LabMonitor Agent

A lightweight monitoring agent for lab environments that provides system monitoring, security features, and remote management capabilities.

## Features

- **System Monitoring**: Track CPU, memory, disk, and process usage
- **Security**: Block processes and websites, exam mode
- **Remote Management**: Execute commands, view system status
- **Offline Mode**: Continue operation without backend connection
- **Auto-Discovery**: Automatically find backend servers on the network

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/labmonitor-agent.git
   cd labmonitor-agent
   ```

2. Install dependencies:
   ```bash
   pip install -e .
   ```

   Or install directly from the directory:
   ```bash
   pip install .
   ```

## Configuration

Create a `lab_agent_config.json` file in the agent directory or specify a custom path:

```json
{
  "BACKEND_URL": "http://your-backend-server:4000",
  "LAB_NAME": "Computer Lab 1",
  "REPORT_INTERVAL": 30,
  "COMMAND_POLL_INTERVAL": 5,
  "LOG_LEVEL": "INFO",
  "ENABLE_SECURITY": true,
  "BLOCKED_PROCESSES": ["cheatengine", "wireshark"],
  "ALLOWED_WEBSITES": ["example.com"],
  "MAX_CPU_USAGE": 80,
  "MAX_MEMORY_USAGE": 85,
  "MAX_DISK_USAGE": 90
}
```

## Usage

### Start the agent:

```bash
python -m labmonitor.agent
```

Or use the installed script:

```bash
labmonitor
```

### Command Line Options:

```
usage: main.py [-h] [--config CONFIG] [--log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}]

LabMonitor Agent

options:
  -h, --help            show this help message and exit
  --config CONFIG       Path to configuration file (default: lab_agent_config.json)
  --log-level {DEBUG,INFO,WARNING,ERROR,CRITICAL}
                        Set the logging level (default: INFO)
```

## Development

### Project Structure

```
labmonitor/
├── agent.py            # Main agent class
├── config/             # Configuration management
│   ├── __init__.py
│   ├── config.py
│   └── settings.py
├── core/               # Core functionality
│   ├── __init__.py
│   ├── system.py       # System monitoring
│   ├── network.py      # Network operations
│   └── security.py     # Security features
└── utils/              # Utility functions
    ├── __init__.py
    ├── logging.py      # Logging utilities
    └── helpers.py      # Helper functions
```

### Running Tests

```bash
# Install test dependencies
pip install -e ".[test]"

# Run tests
pytest
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please read our [contributing guidelines](CONTRIBUTING.md) before submitting pull requests.

## Support

For support, please open an issue on the [GitHub repository](https://github.com/yourusername/labmonitor-agent/issues).Monitor Agent

This directory contains all the LabMonitor agent files and deployment scripts for monitoring lab computers.

## 📁 File Structure

### 🔧 **Core Agent Files**
- **`lab_agent.py`** - Main agent script with DHCP auto-discovery (latest version)
- **`lab_agent_protected.py`** - Protected version of the agent script
- **`lab_agent_config.json`** - Agent configuration file
- **`lab_agent_offline_data.json`** - Offline data storage
- **`lab_deployment_config.json`** - Deployment configuration

### 🧪 **Test Scripts**
- **`test_auto_discovery.py`** - Test DHCP auto-discovery functionality
- **`test_command.py`** - Test command execution
- **`test_message.py`** - Test message broadcasting

### 🚀 **Deployment Scripts**
- **`deploy_dhcp_agent.py`** - Automated DHCP deployment script
- **`mass_deploy.py`** - Mass deployment across multiple computers
- **`install_agent.bat`** - Windows installation script
- **`install_agent.ps1`** - PowerShell installation script
- **`install_agent.sh`** - Linux/macOS installation script

### 📚 **Documentation**
- **`DHCP_AUTO_DISCOVERY.md`** - DHCP auto-discovery documentation
- **`README.md`** - This file

## 🚀 Quick Start

### 1. **Test Auto-Discovery**
```bash
cd agent
python3 test_auto_discovery.py
```

### 2. **Deploy Agent**
```bash
cd agent
python3 deploy_dhcp_agent.py
```

### 3. **Run Agent**
```bash
cd agent
python3 lab_agent.py
```

## 🔧 Platform-Specific Installation

### Windows
```bash
# Run PowerShell script as Administrator
.\install_agent.ps1

# Or run batch file
install_agent.bat
```

### macOS/Linux
```bash
# Make executable and run
chmod +x install_agent.sh
./install_agent.sh
```

## 🧪 Testing

### Test Auto-Discovery
```bash
python3 test_auto_discovery.py
```

### Test Commands
```bash
python3 test_command.py
```

### Test Messages
```bash
python3 test_message.py
```

## 📋 Configuration

### Agent Configuration (`lab_agent_config.json`)
```json
{
  "BACKEND_URL": "http://192.168.1.10:4000/api",
  "LAB_NAME": "Computer Lab",
  "REPORT_INTERVAL": 30,
  "COMMAND_POLL_INTERVAL": 5
}
```

### Deployment Configuration (`lab_deployment_config.json`)
```json
{
  "BACKEND_SERVER": "192.168.1.10",
  "LAB_NAME": "Computer Lab",
  "NETWORK_RANGE": "192.168.1.0/24"
}
```

## 🔍 DHCP Auto-Discovery

The agent includes automatic backend server discovery for DHCP environments:

- **Network Scanning**: Automatically finds backend server
- **Health Validation**: Tests discovered servers
- **Auto-Recovery**: Reconnects when IP changes
- **Offline Mode**: Works without network

See `DHCP_AUTO_DISCOVERY.md` for detailed documentation.

## 🛠️ Troubleshooting

### Common Issues

1. **Agent not connecting**
   ```bash
   # Test auto-discovery
   python3 test_auto_discovery.py
   
   # Check configuration
   cat lab_agent_config.json
   ```

2. **Permission errors**
   ```bash
   # Run as administrator/root
   sudo python3 lab_agent.py
   ```

3. **Network issues**
   ```bash
   # Test network connectivity
   ping 8.8.8.8
   
   # Check local IP
   ipconfig  # Windows
   ifconfig  # macOS/Linux
   ```

## 📊 Features

### ✅ **Core Features**
- Real-time system monitoring
- Process management
- Screen viewing
- Exam mode support
- Message broadcasting
- Screenshot capture

### ✅ **DHCP Support**
- Automatic backend discovery
- IP change detection
- Auto-reconnection
- Offline mode operation

### ✅ **Security Features**
- Process blocking
- Website blocking
- USB device control
- Screenshot prevention
- Task manager disabling

## 🔄 Updates

To update the agent:

1. **Backup current configuration**
   ```bash
   cp lab_agent_config.json lab_agent_config.json.backup
   ```

2. **Replace agent files**
   ```bash
   # Copy new agent files
   cp new_lab_agent.py lab_agent.py
   ```

3. **Test the update**
   ```bash
   python3 test_auto_discovery.py
   ```

## 📞 Support

For issues with the agent:

1. Check the logs in agent output
2. Run test scripts to identify problems
3. Review configuration files
4. Check network connectivity
5. Contact system administrator

---

**Agent Version**: 1.4.0  
**Last Updated**: 2025-01-04  
**Compatibility**: Python 3.8+, All platforms 