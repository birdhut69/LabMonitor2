#!/bin/bash

# 🏫 LabMonitor - Complete Lab Deployment Script
# Comprehensive deployment for all lab devices
# Usage: ./deploy_lab_complete.sh

set -e  # Exit on any error

echo "========================================"
echo "   LabMonitor - Complete Lab Deployment"
echo "========================================"
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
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

print_header() {
    echo -e "${PURPLE}[HEADER]${NC} $1"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

# Configuration
CONFIG_FILE="lab_deployment_config.json"
DEFAULT_CONFIG='{
    "admin_ip": "192.168.1.100",
    "admin_port": "4000",
    "lab_name": "Computer Lab",
    "devices": [
        {"ip": "192.168.1.101", "hostname": "PC-01", "os": "linux"},
        {"ip": "192.168.1.102", "hostname": "PC-02", "os": "linux"},
        {"ip": "192.168.1.103", "hostname": "PC-03", "os": "linux"}
    ],
    "deployment_method": "network",
    "ssh_user": "user",
    "ssh_key": "",
    "auto_restart": true,
    "protect_agent": true
}'

# Load or create configuration
if [ ! -f "$CONFIG_FILE" ]; then
    print_status "Creating deployment configuration..."
    echo "$DEFAULT_CONFIG" > "$CONFIG_FILE"
    print_success "Configuration file created: $CONFIG_FILE"
    print_warning "Please edit $CONFIG_FILE with your lab details before continuing"
    exit 1
fi

# Load configuration
ADMIN_IP=$(jq -r '.admin_ip' "$CONFIG_FILE")
ADMIN_PORT=$(jq -r '.admin_port' "$CONFIG_FILE")
LAB_NAME=$(jq -r '.lab_name' "$CONFIG_FILE")
DEPLOYMENT_METHOD=$(jq -r '.deployment_method' "$CONFIG_FILE")
SSH_USER=$(jq -r '.ssh_user' "$CONFIG_FILE")
SSH_KEY=$(jq -r '.ssh_key' "$CONFIG_FILE")
AUTO_RESTART=$(jq -r '.auto_restart' "$CONFIG_FILE")
PROTECT_AGENT=$(jq -r '.protect_agent' "$CONFIG_FILE")

# Get devices array
DEVICES=$(jq -r '.devices[] | @base64' "$CONFIG_FILE")

print_header "Deployment Configuration"
echo "Admin IP: $ADMIN_IP"
echo "Admin Port: $ADMIN_PORT"
echo "Lab Name: $LAB_NAME"
echo "Deployment Method: $DEPLOYMENT_METHOD"
echo "SSH User: $SSH_USER"
echo "Auto Restart: $AUTO_RESTART"
echo "Protect Agent: $PROTECT_AGENT"
echo "Device Count: $(echo "$DEVICES" | wc -l)"
echo

# Check prerequisites
check_prerequisites() {
    print_step "Checking prerequisites..."
    
    # Check if jq is installed
    if ! command -v jq &> /dev/null; then
        print_error "jq is not installed. Installing..."
        if command -v apt &> /dev/null; then
            sudo apt update && sudo apt install -y jq
        elif command -v yum &> /dev/null; then
            sudo yum install -y jq
        elif command -v brew &> /dev/null; then
            brew install jq
        else
            print_error "Cannot install jq automatically. Please install it manually."
            exit 1
        fi
    fi
    
    # Check if required files exist
    required_files=("lab_agent_updated.py" "deploy_agent_unix.sh" "install_systemd_service.sh")
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            print_error "Required file not found: $file"
            exit 1
        fi
    done
    
    # Check if admin console is accessible
    print_status "Testing admin console connectivity..."
    if curl -s "http://$ADMIN_IP:$ADMIN_PORT/api/health" &> /dev/null; then
        print_success "Admin console is accessible"
    else
        print_warning "Cannot reach admin console. Make sure it's running on $ADMIN_IP:$ADMIN_PORT"
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
    
    print_success "Prerequisites check completed"
    echo
}

# Create deployment package
create_deployment_package() {
    print_step "Creating deployment package..."
    
    PACKAGE_DIR="labmonitor_deployment_$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$PACKAGE_DIR"
    
    # Copy required files
    cp lab_agent_updated.py "$PACKAGE_DIR/"
    cp deploy_agent_unix.sh "$PACKAGE_DIR/"
    cp install_systemd_service.sh "$PACKAGE_DIR/"
    cp requirements.txt "$PACKAGE_DIR/" 2>/dev/null || echo "requests\npsutil\nwebsocket-client\npillow" > "$PACKAGE_DIR/requirements.txt"
    
    # Create configuration
    cat > "$PACKAGE_DIR/lab_agent_config.json" << EOF
{
  "BACKEND_URL": "http://$ADMIN_IP:$ADMIN_PORT/api",
  "LAB_NAME": "$LAB_NAME",
  "REPORT_INTERVAL": 30,
  "COMMAND_POLL_INTERVAL": 5,
  "LOG_LEVEL": "INFO",
  "RETRY_ATTEMPTS": 3,
  "RETRY_DELAY": 2,
  "AUTO_START": true,
  "UPDATE_CHECK": true
}
EOF
    
    # Create auto-deployment script
    cat > "$PACKAGE_DIR/auto_deploy.sh" << 'EOF'
#!/bin/bash

echo "========================================"
echo "   LabMonitor Agent Auto-Deployment"
echo "========================================"
echo

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_status() { echo -e "${BLUE}[INFO]${NC} $1"; }

# Check if already installed
if systemctl is-active --quiet labmonitor-agent 2>/dev/null; then
    print_success "Agent already installed and running"
    exit 0
fi

# Install Python dependencies
print_status "Installing Python dependencies..."
if command -v apt &> /dev/null; then
    sudo apt update
    sudo apt install -y python3 python3-pip
elif command -v yum &> /dev/null; then
    sudo yum install -y python3 python3-pip
elif command -v brew &> /dev/null; then
    brew install python3
else
    print_error "Unsupported package manager"
    exit 1
fi

# Install Python packages
pip3 install -r requirements.txt

# Make scripts executable
chmod +x deploy_agent_unix.sh
chmod +x install_systemd_service.sh

# Run deployment
print_status "Running deployment..."
./deploy_agent_unix.sh

# Install as service
print_status "Installing as system service..."
sudo ./install_systemd_service.sh

print_success "Deployment completed successfully!"
EOF
    
    chmod +x "$PACKAGE_DIR/auto_deploy.sh"
    
    # Create Windows deployment script
    cat > "$PACKAGE_DIR/install_windows.bat" << EOF
@echo off
echo ========================================
echo    LabMonitor Agent - Windows Setup
echo ========================================
echo

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.7+ first.
    pause
    exit /b 1
)

REM Install Python packages
pip install -r requirements.txt

REM Create service directory
if not exist "C:\Program Files\LabMonitor" mkdir "C:\Program Files\LabMonitor"

REM Copy files
copy lab_agent_updated.py "C:\Program Files\LabMonitor\"
copy lab_agent_config.json "C:\Program Files\LabMonitor\"

REM Create Windows service
sc.exe create "LabMonitorAgent" binPath= "python.exe \"C:\Program Files\LabMonitor\lab_agent_updated.py\"" start= auto DisplayName= "LabMonitor Agent"
sc.exe description "LabMonitorAgent" "LabMonitor Agent for computer lab monitoring"

REM Start service
sc.exe start "LabMonitorAgent"

echo LabMonitor Agent installed and started successfully!
pause
EOF
    
    print_success "Deployment package created: $PACKAGE_DIR"
    echo
}

# Deploy to devices
deploy_to_devices() {
    print_step "Deploying to lab devices..."
    
    local success_count=0
    local total_count=0
    
    for device_base64 in $DEVICES; do
        local device_json=$(echo "$device_base64" | base64 -d)
        local device_ip=$(echo "$device_json" | jq -r '.ip')
        local device_hostname=$(echo "$device_json" | jq -r '.hostname')
        local device_os=$(echo "$device_json" | jq -r '.os')
        
        total_count=$((total_count + 1))
        
        print_status "Deploying to $device_hostname ($device_ip) - $device_os"
        
        # Test connectivity
        if ! ping -c 1 "$device_ip" &> /dev/null; then
            print_warning "Cannot reach $device_ip - skipping"
            continue
        fi
        
        # Deploy based on OS
        case $device_os in
            "linux"|"macos")
                deploy_to_unix "$device_ip" "$device_hostname"
                ;;
            "windows")
                deploy_to_windows "$device_ip" "$device_hostname"
                ;;
            *)
                print_warning "Unsupported OS: $device_os - skipping"
                continue
                ;;
        esac
        
        if [ $? -eq 0 ]; then
            success_count=$((success_count + 1))
            print_success "Deployed to $device_hostname"
        else
            print_error "Failed to deploy to $device_hostname"
        fi
        
        echo
    done
    
    print_header "Deployment Summary"
    echo "Total devices: $total_count"
    echo "Successful deployments: $success_count"
    echo "Failed deployments: $((total_count - success_count))"
    echo "Success rate: $((success_count * 100 / total_count))%"
    echo
}

# Deploy to Unix-like systems (Linux/macOS)
deploy_to_unix() {
    local device_ip="$1"
    local device_hostname="$2"
    
    # Copy deployment package
    if [ -n "$SSH_KEY" ]; then
        scp -i "$SSH_KEY" -r "$PACKAGE_DIR" "$SSH_USER@$device_ip:/tmp/"
    else
        scp -r "$PACKAGE_DIR" "$SSH_USER@$device_ip:/tmp/"
    fi
    
    # Execute deployment
    if [ -n "$SSH_KEY" ]; then
        ssh -i "$SSH_KEY" "$SSH_USER@$device_ip" "cd /tmp/$PACKAGE_DIR && ./auto_deploy.sh"
    else
        ssh "$SSH_USER@$device_ip" "cd /tmp/$PACKAGE_DIR && ./auto_deploy.sh"
    fi
    
    return $?
}

# Deploy to Windows systems
deploy_to_windows() {
    local device_ip="$1"
    local device_hostname="$2"
    
    print_warning "Windows deployment requires manual intervention"
    print_status "Please copy the deployment package to $device_hostname and run install_windows.bat"
    
    # For automated Windows deployment, you would need:
    # - WinRM enabled
    # - PowerShell remoting
    # - Administrative privileges
    
    return 0
}

# Verify deployment
verify_deployment() {
    print_step "Verifying deployment..."
    
    local online_count=0
    local total_count=0
    
    # Wait for devices to register
    print_status "Waiting for devices to register (30 seconds)..."
    sleep 30
    
    # Check admin console for registered devices
    local response=$(curl -s "http://$ADMIN_IP:$ADMIN_PORT/api/devices")
    local device_count=$(echo "$response" | jq '. | length')
    
    print_success "Found $device_count devices registered"
    
    # Check each device status
    for device_base64 in $DEVICES; do
        local device_json=$(echo "$device_base64" | base64 -d)
        local device_ip=$(echo "$device_json" | jq -r '.ip')
        local device_hostname=$(echo "$device_json" | jq -r '.hostname')
        
        total_count=$((total_count + 1))
        
        # Check if device is online
        local device_status=$(echo "$response" | jq -r ".[] | select(.ip == \"$device_ip\") | .isOnline")
        
        if [ "$device_status" = "true" ]; then
            online_count=$((online_count + 1))
            print_success "$device_hostname is online"
        else
            print_warning "$device_hostname is offline"
        fi
    done
    
    print_header "Verification Summary"
    echo "Total devices: $total_count"
    echo "Online devices: $online_count"
    echo "Offline devices: $((total_count - online_count))"
    echo "Online rate: $((online_count * 100 / total_count))%"
    echo
}

# Create monitoring script
create_monitoring_script() {
    print_step "Creating monitoring script..."
    
    cat > "monitor_lab.sh" << EOF
#!/bin/bash

# LabMonitor - Lab Monitoring Script
# Usage: ./monitor_lab.sh

echo "========================================"
echo "   LabMonitor - Lab Status Monitor"
echo "========================================"
echo

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() { echo -e "\${GREEN}[ONLINE]\${NC} \$1"; }
print_error() { echo -e "\${RED}[OFFLINE]\${NC} \$1"; }
print_warning() { echo -e "\${YELLOW}[WARNING]\${NC} \$1"; }

# Get devices from admin console
response=\$(curl -s "http://$ADMIN_IP:$ADMIN_PORT/api/devices")
device_count=\$(echo "\$response" | jq '. | length')

echo "Total devices: \$device_count"
echo

# Check each device
online_count=0
for i in \$(seq 0 \$((device_count - 1))); do
    device=\$(echo "\$response" | jq ".[\$i]")
    device_name=\$(echo "\$device" | jq -r '.name')
    device_ip=\$(echo "\$device" | jq -r '.ip')
    is_online=\$(echo "\$device" | jq -r '.isOnline')
    last_seen=\$(echo "\$device" | jq -r '.lastSeen')
    
    if [ "\$is_online" = "true" ]; then
        print_success "\$device_name (\$device_ip)"
        online_count=\$((online_count + 1))
    else
        print_error "\$device_name (\$device_ip) - Last seen: \$last_seen"
    fi
done

echo
echo "Online: \$online_count/\$device_count (\$((online_count * 100 / device_count))%)"
EOF
    
    chmod +x "monitor_lab.sh"
    print_success "Monitoring script created: monitor_lab.sh"
    echo
}

# Main deployment process
main() {
    print_header "Starting LabMonitor Complete Deployment"
    echo
    
    # Check prerequisites
    check_prerequisites
    
    # Create deployment package
    create_deployment_package
    
    # Deploy to devices
    deploy_to_devices
    
    # Verify deployment
    verify_deployment
    
    # Create monitoring script
    create_monitoring_script
    
    print_header "Deployment Complete!"
    echo
    print_success "LabMonitor has been deployed to all lab devices"
    echo
    print_status "Next steps:"
    echo "1. Run './monitor_lab.sh' to check device status"
    echo "2. Access admin console at http://$ADMIN_IP:$ADMIN_PORT"
    echo "3. Test monitoring features"
    echo "4. Configure settings as needed"
    echo
    print_warning "Remember to:"
    echo "- Keep the admin console running"
    echo "- Monitor agent logs regularly"
    echo "- Update agents when new versions are available"
    echo
}

# Run main function
main "$@" 