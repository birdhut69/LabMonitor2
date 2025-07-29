#!/bin/bash

# LabMonitor - Systemd Service Installer
# Run with: sudo ./install_systemd_service.sh

echo "========================================"
echo "   LabMonitor - Systemd Service Setup"
echo "========================================"
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    print_error "This script must be run as root (use sudo)"
    exit 1
fi

print_success "Running with root privileges"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed!"
    exit 1
fi

print_success "Python found:"
python3 --version
echo

# Get current directory
CURRENT_DIR=$(pwd)
AGENT_SCRIPT="$CURRENT_DIR/lab_agent_updated.py"

# Check if agent script exists
if [ ! -f "$AGENT_SCRIPT" ]; then
    print_error "lab_agent_updated.py not found!"
    echo "Make sure the script is in the same folder as this installer."
    exit 1
fi

# Get admin IP from config or user input
if [ -f "offline_lab_config.json" ]; then
    ADMIN_IP=$(grep -o '"admin_ip": *"[^"]*"' offline_lab_config.json | cut -d'"' -f4)
    print_status "Admin IP from config: $ADMIN_IP"
else
    read -p "Enter Admin Computer IP (e.g., 192.168.1.100): " ADMIN_IP
fi

# Create systemd service file
print_status "Creating systemd service file..."

cat > /etc/systemd/system/labmonitor-agent.service << EOF
[Unit]
Description=LabMonitor Agent Service
After=network.target
Wants=network.target

[Service]
Type=simple
User=root
Group=root
WorkingDirectory=$CURRENT_DIR
ExecStart=/usr/bin/python3 $AGENT_SCRIPT
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=labmonitor-agent

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$CURRENT_DIR

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
EOF

print_success "Service file created"
echo

# Reload systemd
print_status "Reloading systemd..."
systemctl daemon-reload

# Enable service
print_status "Enabling service..."
systemctl enable labmonitor-agent.service

# Start service
print_status "Starting LabMonitor Agent Service..."
systemctl start labmonitor-agent.service

if systemctl is-active --quiet labmonitor-agent.service; then
    print_success "Service started successfully!"
else
    print_warning "Could not start service automatically"
    print_status "Service will start on next boot"
fi

# Create cron job as backup
print_status "Creating cron job backup..."
(crontab -l 2>/dev/null; echo "@reboot cd $CURRENT_DIR && /usr/bin/python3 $AGENT_SCRIPT > /var/log/labmonitor-agent.log 2>&1") | crontab -

# Create log rotation
print_status "Creating log rotation..."
cat > /etc/logrotate.d/labmonitor-agent << EOF
/var/log/labmonitor-agent.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create 644 root root
}
EOF

# Set up monitoring script
print_status "Creating monitoring script..."
cat > /usr/local/bin/labmonitor-monitor.sh << 'EOF'
#!/bin/bash
# LabMonitor Agent Monitor Script

SERVICE_NAME="labmonitor-agent"
LOG_FILE="/var/log/labmonitor-agent.log"
MAX_RESTARTS=5
RESTART_COUNT_FILE="/tmp/labmonitor-restart-count"

# Get restart count
if [ -f "$RESTART_COUNT_FILE" ]; then
    RESTART_COUNT=$(cat "$RESTART_COUNT_FILE")
else
    RESTART_COUNT=0
fi

# Check if service is running
if ! systemctl is-active --quiet $SERVICE_NAME; then
    echo "$(date): Service $SERVICE_NAME is not running" >> $LOG_FILE
    
    if [ $RESTART_COUNT -lt $MAX_RESTARTS ]; then
        echo "$(date): Attempting to restart service (attempt $((RESTART_COUNT + 1)))" >> $LOG_FILE
        systemctl restart $SERVICE_NAME
        echo $((RESTART_COUNT + 1)) > $RESTART_COUNT_FILE
    else
        echo "$(date): Maximum restart attempts reached. Service may need manual intervention." >> $LOG_FILE
    fi
else
    # Reset restart count if service is running
    if [ $RESTART_COUNT -gt 0 ]; then
        echo 0 > $RESTART_COUNT_FILE
    fi
fi
EOF

chmod +x /usr/local/bin/labmonitor-monitor.sh

# Add monitoring to crontab
(crontab -l 2>/dev/null; echo "*/2 * * * * /usr/local/bin/labmonitor-monitor.sh") | crontab -

# Display service status
echo
echo "========================================"
echo "    Service Installation Complete"
echo "========================================"
echo
echo "Service Name: labmonitor-agent"
echo "Display Name: LabMonitor Agent Service"
echo "Startup Type: Automatic"
echo "Status: $(systemctl is-active labmonitor-agent.service)"
echo
echo "Protection Features:"
echo "- Systemd Service (Auto-start)"
echo "- Cron job backup"
echo "- Auto-restart on failure"
echo "- Log rotation"
echo "- Monitoring script"
echo
echo "Service Commands:"
echo "- Start: sudo systemctl start labmonitor-agent"
echo "- Stop: sudo systemctl stop labmonitor-agent"
echo "- Status: sudo systemctl status labmonitor-agent"
echo "- Logs: sudo journalctl -u labmonitor-agent -f"
echo "- Remove: sudo systemctl disable labmonitor-agent"
echo

# Show service status
print_status "Current service status:"
systemctl status labmonitor-agent.service --no-pager -l

echo
print_success "LabMonitor Agent is now protected and will start automatically!"
print_status "The service cannot be easily stopped by regular users."
print_status "Service will restart automatically if stopped."
echo 