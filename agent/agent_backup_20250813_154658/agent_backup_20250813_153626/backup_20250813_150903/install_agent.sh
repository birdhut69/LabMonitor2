#!/bin/bash
# LabMonitor Agent Installation Script for Linux/macOS
# This script installs the LabMonitor agent with automatic startup and admin privileges

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
AGENT_NAME="labmonitor-agent"
AGENT_DIR="/opt/labmonitor"
SERVICE_NAME="labmonitor-agent"
BACKEND_URL=""
LAB_NAME=""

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
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  LabMonitor Agent Installer${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root (use sudo)"
        exit 1
    fi
}

# Detect operating system
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        if [[ -f /etc/debian_version ]]; then
            DISTRO="debian"
        elif [[ -f /etc/redhat-release ]]; then
            DISTRO="redhat"
        else
            DISTRO="other"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        DISTRO="macos"
    else
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
    fi
    print_status "Detected OS: $OS ($DISTRO)"
}

# Install dependencies
install_dependencies() {
    print_status "Installing dependencies..."
    
    if [[ "$OS" == "linux" ]]; then
        if [[ "$DISTRO" == "debian" ]]; then
            apt-get update
            apt-get install -y python3 python3-pip python3-venv curl wget
        elif [[ "$DISTRO" == "redhat" ]]; then
            yum update -y
            yum install -y python3 python3-pip curl wget
        fi
    elif [[ "$OS" == "macos" ]]; then
        # Check if Homebrew is installed
        if ! command -v brew &> /dev/null; then
            print_warning "Homebrew not found. Installing Homebrew..."
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        fi
        brew install python3 curl wget
    fi
    
    # Install Python dependencies
    pip3 install --upgrade pip
    pip3 install requests psutil websocket-client pillow
}

# Create agent directory and copy files
setup_agent_directory() {
    print_status "Setting up agent directory..."
    
    # Create directory
    mkdir -p "$AGENT_DIR"
    
    # Copy agent script
    cp lab_agent_updated.py "$AGENT_DIR/$AGENT_NAME.py"
    chmod +x "$AGENT_DIR/$AGENT_NAME.py"
    
    # Create configuration file
    cat > "$AGENT_DIR/lab_agent_config.json" << EOF
{
    "BACKEND_URL": "$BACKEND_URL",
    "LAB_NAME": "$LAB_NAME",
    "REPORT_INTERVAL": 30,
    "COMMAND_POLL_INTERVAL": 5,
    "LOG_LEVEL": "INFO",
    "RETRY_ATTEMPTS": 3,
    "RETRY_DELAY": 2,
    "AUTO_START": true,
    "UPDATE_CHECK": true,
    "MAX_CPU_PERCENT": 80,
    "MAX_MEMORY_PERCENT": 85,
    "SCREEN_VIEWING_INTERVAL": 5000,
    "EXAM_MONITORING_INTERVAL": 10,
    "PROCESS_SCAN_LIMIT": 100,
    "ENABLE_RESOURCE_PROTECTION": true
}
EOF
    
    # Create log directory
    mkdir -p "$AGENT_DIR/logs"
    chmod 755 "$AGENT_DIR"
    chmod 644 "$AGENT_DIR/lab_agent_config.json"
}

# Create systemd service (Linux)
create_systemd_service() {
    print_status "Creating systemd service..."
    
    cat > "/etc/systemd/system/$SERVICE_NAME.service" << EOF
[Unit]
Description=LabMonitor Agent
After=network.target
Wants=network.target

[Service]
Type=simple
User=root
Group=root
WorkingDirectory=$AGENT_DIR
ExecStart=/usr/bin/python3 $AGENT_DIR/$AGENT_NAME.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=$SERVICE_NAME

# Security settings
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$AGENT_DIR
PrivateTmp=true
PrivateDevices=true
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true

[Install]
WantedBy=multi-user.target
EOF
    
    # Reload systemd and enable service
    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME"
    print_status "Systemd service created and enabled"
}

# Create launchd service (macOS)
create_launchd_service() {
    print_status "Creating launchd service..."
    
    cat > "/Library/LaunchDaemons/com.labmonitor.agent.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.labmonitor.agent</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>$AGENT_DIR/$AGENT_NAME.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$AGENT_DIR</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$AGENT_DIR/logs/agent.log</string>
    <key>StandardErrorPath</key>
    <string>$AGENT_DIR/logs/agent_error.log</string>
    <key>UserName</key>
    <string>root</string>
    <key>GroupName</key>
    <string>wheel</string>
</dict>
</plist>
EOF
    
    # Set proper permissions
    chown root:wheel "/Library/LaunchDaemons/com.labmonitor.agent.plist"
    chmod 644 "/Library/LaunchDaemons/com.labmonitor.agent.plist"
    
    # Load the service
    launchctl load "/Library/LaunchDaemons/com.labmonitor.agent.plist"
    print_status "Launchd service created and loaded"
}

# Create startup script
create_startup_script() {
    print_status "Creating startup script..."
    
    cat > "$AGENT_DIR/start_agent.sh" << 'EOF'
#!/bin/bash
# LabMonitor Agent Startup Script

AGENT_DIR="/opt/labmonitor"
AGENT_SCRIPT="$AGENT_DIR/labmonitor-agent.py"
LOG_FILE="$AGENT_DIR/logs/agent.log"

# Create log directory if it doesn't exist
mkdir -p "$AGENT_DIR/logs"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Check if agent is already running
if pgrep -f "labmonitor-agent.py" > /dev/null; then
    log_message "Agent is already running"
    exit 0
fi

# Start the agent
log_message "Starting LabMonitor Agent..."
cd "$AGENT_DIR"
exec python3 "$AGENT_SCRIPT" >> "$LOG_FILE" 2>&1
EOF
    
    chmod +x "$AGENT_DIR/start_agent.sh"
}

# Create uninstall script
create_uninstall_script() {
    print_status "Creating uninstall script..."
    
    cat > "$AGENT_DIR/uninstall.sh" << EOF
#!/bin/bash
# LabMonitor Agent Uninstall Script

print_status() {
    echo -e "\033[0;32m[INFO]\033[0m \$1"
}

print_error() {
    echo -e "\033[0;31m[ERROR]\033[0m \$1"
}

# Stop and disable service
if [[ "\$OSTYPE" == "linux-gnu"* ]]; then
    systemctl stop labmonitor-agent 2>/dev/null || true
    systemctl disable labmonitor-agent 2>/dev/null || true
    rm -f /etc/systemd/system/labmonitor-agent.service
    systemctl daemon-reload
elif [[ "\$OSTYPE" == "darwin"* ]]; then
    launchctl unload /Library/LaunchDaemons/com.labmonitor.agent.plist 2>/dev/null || true
    rm -f /Library/LaunchDaemons/com.labmonitor.agent.plist
fi

# Remove agent directory
rm -rf /opt/labmonitor

print_status "LabMonitor Agent has been uninstalled"
EOF
    
    chmod +x "$AGENT_DIR/uninstall.sh"
}

# Test agent installation
test_agent() {
    print_status "Testing agent installation..."
    
    # Test Python script
    if python3 "$AGENT_DIR/$AGENT_NAME.py" --help > /dev/null 2>&1; then
        print_status "Agent script test passed"
    else
        print_warning "Agent script test failed (this is normal if no --help option)"
    fi
    
    # Test configuration
    if [[ -f "$AGENT_DIR/lab_agent_config.json" ]]; then
        print_status "Configuration file created successfully"
    else
        print_error "Configuration file not found"
        exit 1
    fi
}

# Main installation function
main() {
    print_header
    
    # Check root privileges
    check_root
    
    # Detect OS
    detect_os
    
    # Get configuration
    echo
    read -p "Enter LabMonitor Backend URL (e.g., http://192.168.1.100:4000/api): " BACKEND_URL
    read -p "Enter Lab Name (e.g., Computer Lab 1): " LAB_NAME
    
    if [[ -z "$BACKEND_URL" || -z "$LAB_NAME" ]]; then
        print_error "Backend URL and Lab Name are required"
        exit 1
    fi
    
    # Install dependencies
    install_dependencies
    
    # Setup agent directory
    setup_agent_directory
    
    # Create startup service
    if [[ "$OS" == "linux" ]]; then
        create_systemd_service
    elif [[ "$OS" == "macos" ]]; then
        create_launchd_service
    fi
    
    # Create startup script
    create_startup_script
    
    # Create uninstall script
    create_uninstall_script
    
    # Test installation
    test_agent
    
    print_status "Installation completed successfully!"
    echo
    print_status "Agent will start automatically on boot"
    print_status "Agent directory: $AGENT_DIR"
    print_status "Logs: $AGENT_DIR/logs/"
    print_status "Configuration: $AGENT_DIR/lab_agent_config.json"
    echo
    print_status "To start the agent now, run:"
    if [[ "$OS" == "linux" ]]; then
        echo "  systemctl start labmonitor-agent"
    elif [[ "$OS" == "macos" ]]; then
        echo "  launchctl start com.labmonitor.agent"
    fi
    echo
    print_status "To check status, run:"
    if [[ "$OS" == "linux" ]]; then
        echo "  systemctl status labmonitor-agent"
    elif [[ "$OS" == "macos" ]]; then
        echo "  launchctl list | grep labmonitor"
    fi
    echo
    print_status "To uninstall, run: $AGENT_DIR/uninstall.sh"
}

# Run main function
main "$@" 