#!/bin/bash

# LabMonitor Agent - Unix/Linux/macOS Setup
# Make this script executable: chmod +x deploy_agent_unix.sh

echo "========================================"
echo "   LabMonitor Agent - Unix Setup"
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

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed!"
    echo "Please install Python 3.7+ from https://www.python.org/downloads/"
    echo "Or use your package manager:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip"
    echo "  macOS: brew install python3"
    exit 1
fi

print_success "Python found:"
python3 --version
echo

# Check if required packages are installed
print_status "Checking required packages..."
if ! python3 -c "import requests, psutil" &> /dev/null; then
    print_status "Installing required packages..."
    pip3 install requests psutil
    if [ $? -ne 0 ]; then
        print_error "Failed to install required packages!"
        echo "Try running: sudo pip3 install requests psutil"
        exit 1
    fi
    print_success "Packages installed successfully!"
else
    print_success "Required packages already installed!"
fi
echo

# Check if agent script exists
if [ ! -f "lab_agent_updated.py" ]; then
    print_error "lab_agent_updated.py not found!"
    echo "Please make sure the agent script is in the same folder as this script."
    exit 1
fi

# Get admin computer IP
print_status "Please enter the admin computer IP address:"
echo "Example: 192.168.1.100"
read -p "Admin IP: " ADMIN_IP

# Validate IP format (basic check)
if [[ ! $ADMIN_IP =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    print_error "Invalid IP address format!"
    exit 1
fi

# Test network connectivity
print_status "Testing connection to admin computer..."
if ping -c 1 $ADMIN_IP &> /dev/null; then
    print_success "Network connectivity confirmed!"
else
    print_warning "Cannot ping admin computer. This might be normal if ping is blocked."
    print_status "Continuing anyway..."
fi
echo

# Create configuration file
print_status "Creating configuration file..."
cat > lab_agent_config.json << EOF
{
  "BACKEND_URL": "http://$ADMIN_IP:4000/api",
  "LAB_NAME": "Computer Lab"
}
EOF

print_success "Configuration created!"
echo

# Make agent script executable
chmod +x lab_agent_updated.py

# Start the agent
print_status "Starting LabMonitor Agent..."
echo "Press Ctrl+C to stop the agent"
echo
echo "========================================"
echo "    Agent is starting..."
echo "========================================"
echo

python3 lab_agent_updated.py

echo
print_status "Agent stopped." 