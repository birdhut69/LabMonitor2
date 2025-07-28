#!/bin/bash

# LabMonitor Agent v2.0 Installation Script
# This script installs and configures the enhanced LabMonitor agent

set -e

echo "🚀 LabMonitor Agent v2.0 Installation"
echo "======================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}[HEADER]${NC} $1"
}

# Check if running as root (for some operations)
check_root() {
    if [[ $EUID -eq 0 ]]; then
        print_warning "Running as root. Some operations may require elevated privileges."
    fi
}

# Check Python version
check_python() {
    print_status "Checking Python version..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        print_status "Python3 found: $PYTHON_VERSION"
        
        # Check if version is 3.7 or higher
        if python3 -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)"; then
            print_status "Python version is compatible"
        else
            print_error "Python 3.7 or higher is required"
            exit 1
        fi
    else
        print_error "Python3 is not installed"
        print_status "Please install Python 3.7 or higher"
        exit 1
    fi
}

# Install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    
    # Check if pip is available
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is not installed"
        print_status "Please install pip3 first"
        exit 1
    fi
    
    # Install required packages
    pip3 install --upgrade pip
    pip3 install psutil requests urllib3
    
    print_status "Dependencies installed successfully"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p logs
    mkdir -p backups
    mkdir -p config
    
    print_status "Directories created"
}

# Setup configuration
setup_config() {
    print_status "Setting up configuration..."
    
    if [ ! -f "agent_config.json" ]; then
        print_warning "Configuration file not found, creating default..."
        cat > agent_config.json << 'EOF'
{
  "agent_info": {
    "version": "2.0",
    "name": "LabMonitor Agent",
    "description": "Enhanced monitoring and control agent for college lab PCs"
  },
  "server": {
    "heartbeat_interval": 10,
    "metrics_interval": 30,
    "security_audit_interval": 300,
    "max_retries": 3,
    "retry_delay": 5,
    "timeout": 15
  },
  "logging": {
    "log_level": "INFO",
    "max_log_size": 10485760,
    "backup_count": 5,
    "log_directory": "logs"
  },
  "monitoring": {
    "enable_security_audit": true,
    "enable_performance_tracking": true,
    "enable_process_monitoring": true,
    "enable_network_monitoring": true,
    "enable_usb_monitoring": true,
    "max_metrics_history": 1000,
    "max_command_history": 100
  },
  "security": {
    "allowed_commands": [
      "lock",
      "shutdown", 
      "restart",
      "block_websites",
      "block_processes",
      "show_message",
      "start_exam_mode",
      "stop_exam_mode",
      "start_screen_sharing",
      "stop_screen_sharing",
      "security_audit",
      "update_agent",
      "backup_data",
      "restore_data"
    ],
    "suspicious_process_keywords": [
      "keylogger",
      "spyware", 
      "hack",
      "crack",
      "cheat",
      "bypass"
    ],
    "blocked_websites_default": [
      "facebook.com",
      "twitter.com",
      "instagram.com",
      "youtube.com",
      "netflix.com"
    ],
    "blocked_processes_default": [
      "chrome.exe",
      "firefox.exe",
      "msedge.exe",
      "discord.exe",
      "steam.exe"
    ]
  },
  "exam_mode": {
    "default_settings": {
      "block_internet": true,
      "disable_printing": true,
      "disable_usb": true,
      "lock_screens": false,
      "disable_task_manager": true,
      "disable_alt_tab": false,
      "monitor_screens": false,
      "prevent_screenshot": false,
      "disable_right_click": false
    }
  },
  "performance": {
    "cpu_threshold_warning": 80,
    "cpu_threshold_critical": 95,
    "memory_threshold_warning": 85,
    "memory_threshold_critical": 95,
    "disk_threshold_warning": 90,
    "disk_threshold_critical": 95
  },
  "backup": {
    "auto_backup_interval": 86400,
    "backup_retention_days": 7,
    "backup_directory": "backups"
  },
  "notifications": {
    "enable_desktop_notifications": true,
    "enable_sound_alerts": false,
    "notification_timeout": 5000
  },
  "advanced": {
    "enable_ssl_verification": false,
    "enable_proxy": false,
    "proxy_url": "",
    "enable_debug_mode": false,
    "enable_verbose_logging": false
  }
}
EOF
        print_status "Default configuration created"
    else
        print_status "Configuration file already exists"
    fi
}

# Make agent executable
make_executable() {
    print_status "Making agent executable..."
    
    if [ -f "lab_agent_v2.py" ]; then
        chmod +x lab_agent_v2.py
        print_status "Agent made executable"
    else
        print_error "Agent file (lab_agent_v2.py) not found"
        exit 1
    fi
}

# Create systemd service (Linux)
create_systemd_service() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        print_status "Creating systemd service for Linux..."
        
        SERVICE_FILE="/etc/systemd/system/labmonitor-agent.service"
        
        if [ -w "/etc/systemd/system" ] || [ "$EUID" -eq 0 ]; then
            cat > "$SERVICE_FILE" << EOF
[Unit]
Description=LabMonitor Agent
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(which python3) $(pwd)/lab_agent_v2.py \$SERVER_URL \$DEVICE_NAME \$LAB_NAME
Restart=always
RestartSec=10
Environment=SERVER_URL=http://localhost:4000
Environment=DEVICE_NAME=\$HOSTNAME
Environment=LAB_NAME=Default-Lab

[Install]
WantedBy=multi-user.target
EOF
            print_status "Systemd service created: $SERVICE_FILE"
            print_status "To enable: sudo systemctl enable labmonitor-agent"
            print_status "To start: sudo systemctl start labmonitor-agent"
        else
            print_warning "Cannot create systemd service (requires root privileges)"
        fi
    fi
}

# Create launchd service (macOS)
create_launchd_service() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        print_status "Creating launchd service for macOS..."
        
        PLIST_FILE="$HOME/Library/LaunchAgents/com.labmonitor.agent.plist"
        
        cat > "$PLIST_FILE" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.labmonitor.agent</string>
    <key>ProgramArguments</key>
    <array>
        <string>$(which python3)</string>
        <string>$(pwd)/lab_agent_v2.py</string>
        <string>\$SERVER_URL</string>
        <string>\$DEVICE_NAME</string>
        <string>\$LAB_NAME</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$(pwd)</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$(pwd)/logs/agent.out</string>
    <key>StandardErrorPath</key>
    <string>$(pwd)/logs/agent.err</string>
    <key>EnvironmentVariables</key>
    <dict>
        <key>SERVER_URL</key>
        <string>http://localhost:4000</string>
        <key>DEVICE_NAME</key>
        <string>\$HOSTNAME</string>
        <key>LAB_NAME</key>
        <string>Default-Lab</string>
    </dict>
</dict>
</plist>
EOF
        print_status "Launchd service created: $PLIST_FILE"
        print_status "To load: launchctl load $PLIST_FILE"
        print_status "To unload: launchctl unload $PLIST_FILE"
    fi
}

# Create startup script
create_startup_script() {
    print_status "Creating startup script..."
    
    cat > start_agent.sh << 'EOF'
#!/bin/bash

# LabMonitor Agent Startup Script

# Configuration
SERVER_URL=${SERVER_URL:-"http://localhost:4000"}
DEVICE_NAME=${DEVICE_NAME:-"$(hostname)"}
LAB_NAME=${LAB_NAME:-"Default-Lab"}

# Change to script directory
cd "$(dirname "$0")"

# Start the agent
echo "Starting LabMonitor Agent..."
echo "Server: $SERVER_URL"
echo "Device: $DEVICE_NAME"
echo "Lab: $LAB_NAME"

python3 lab_agent_v2.py "$SERVER_URL" "$DEVICE_NAME" "$LAB_NAME"
EOF
    
    chmod +x start_agent.sh
    print_status "Startup script created: start_agent.sh"
}

# Test installation
test_installation() {
    print_status "Testing installation..."
    
    # Test Python imports
    if python3 -c "import psutil, requests, urllib3; print('All dependencies imported successfully')"; then
        print_status "Dependencies test passed"
    else
        print_error "Dependencies test failed"
        exit 1
    fi
    
    # Test agent file
    if [ -f "lab_agent_v2.py" ] && [ -x "lab_agent_v2.py" ]; then
        print_status "Agent file test passed"
    else
        print_error "Agent file test failed"
        exit 1
    fi
    
    print_status "Installation test completed successfully"
}

# Main installation process
main() {
    print_header "Starting LabMonitor Agent v2.0 Installation"
    
    check_root
    check_python
    install_dependencies
    create_directories
    setup_config
    make_executable
    create_systemd_service
    create_launchd_service
    create_startup_script
    test_installation
    
    print_header "Installation Completed Successfully!"
    echo ""
    print_status "Next steps:"
    echo "1. Configure your server URL, device name, and lab name"
    echo "2. Run: ./start_agent.sh"
    echo "3. Or set environment variables and run: python3 lab_agent_v2.py <server_url> <device_name> <lab_name>"
    echo ""
    print_status "Configuration file: agent_config.json"
    print_status "Logs directory: logs/"
    print_status "Backups directory: backups/"
    echo ""
    print_status "For help: python3 lab_agent_v2.py --help"
}

# Run main function
main "$@" 