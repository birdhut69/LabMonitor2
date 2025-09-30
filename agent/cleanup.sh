#!/bin/bash

# Create backup directory with timestamp
BACKUP_DIR="agent_backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

# Move all files to backup except the ones we want to keep
for file in *; do
    if [[ "$file" != "labmonitor_simple.py" && 
          "$file" != "requirements-minimal.txt" && 
          "$file" != "agent_config.json" && 
          "$file" != "README.md" && 
          "$file" != "cleanup.sh" && 
          "$file" != "DEPLOYMENT_GUIDE.md" ]]; then
        mv "$file" "$BACKUP_DIR/" 2>/dev/null
    fi
done

# Create a clean README if it doesn't exist
if [ ! -f README.md ]; then
    cat > README.md << 'EOL'
# LabMonitor Agent

A lightweight monitoring agent for lab environments.

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements-minimal.txt
   ```

2. Configure the agent:
   ```bash
   cp agent_config.json.example agent_config.json
   # Edit agent_config.json with your settings
   ```

3. Run the agent:
   ```bash
   python3 labmonitor_simple.py
   ```

## Configuration

Edit `agent_config.json` to configure the agent:
- `BACKEND_URL`: Your dashboard URL
- `DEVICE_NAME`: Display name for this device
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `REPORT_INTERVAL`: Status report interval in seconds
- `OFFLINE_MODE`: Set to true to disable backend communication

## Deployment

See `DEPLOYMENT_GUIDE.md` for detailed deployment instructions.
EOL
fi

echo "Cleanup complete. Old files moved to $BACKUP_DIR"
echo "Current directory contents:"
ls -la
