# ZeroTier Setup for LabMonitor

## What is ZeroTier?
ZeroTier creates a virtual network that allows devices to communicate as if they're on the same local network, even when they're miles apart.

## Setup Steps:

### 1. Create ZeroTier Network
1. Go to https://my.zerotier.com/
2. Sign up for free account
3. Create a new network
4. Copy the Network ID (10-digit hex code)

### 2. Install ZeroTier on Mac (Backend Server)
```bash
# Install ZeroTier
curl -s https://install.zerotier.com | sudo bash

# Join your network
sudo zerotier-cli join YOUR_NETWORK_ID

# Get your Mac's ZeroTier IP
sudo zerotier-cli listnetworks
```

### 3. Install ZeroTier on Windows PCs (Agents)
1. Download from https://www.zerotier.com/download/
2. Install and run
3. Join the same network ID
4. Get the ZeroTier IP address

### 4. Update Agent Config
Use the Mac's ZeroTier IP instead of local IP:
```json
{
  "BACKEND_URL": "http://10.147.20.100:4000/api",
  "LAB_NAME": "Lab A", 
  "REPORT_INTERVAL": 10
}
```

## Benefits:
- ✅ Works from anywhere (home, office, different networks)
- ✅ Secure encrypted communication
- ✅ No port forwarding needed
- ✅ Free for up to 25 devices 