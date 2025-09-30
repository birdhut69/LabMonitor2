#!/bin/bash
# Cleanup script for LabMonitor Agent

echo "Starting cleanup..."

# Create a backup directory with timestamp
BACKUP_DIR="backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

# Files to keep (whitelist)
KEEP_FILES=(
  "labmonitor_agent.py"
  "lab_agent_config.json"
  "labmonitor_settings.json"
  "requirements.txt"
  "README.md"
  "DEPLOYMENT_GUIDE.md"
)

# Move files to backup before removing
echo "Creating backup in $BACKUP_DIR..."
for file in *; do
  if [[ ! " ${KEEP_FILES[@]} " =~ " ${file} " ]]; then
    if [ -f "$file" ] || [ -d "$file" ]; then
      mv "$file" "$BACKUP_DIR/"
      echo "Moved to backup: $file"
    fi
  fi
  
  # Also keep the backup directory itself
  if [ "$file" == "backup_"* ] && [ -d "$file" ]; then
    echo "Keeping backup directory: $file"
  fi
done

# Create a minimal requirements.txt if it doesn't exist
if [ ! -f "requirements.txt" ]; then
  echo "Creating minimal requirements.txt..."
  cat > requirements.txt << EOL
psutil>=5.9.0
requests>=2.28.1
EOL
fi

echo "Cleanup complete!"
echo "Original files have been moved to: $BACKUP_DIR"
echo ""
echo "To install dependencies, run:"
echo "pip install -r requirements.txt"
echo ""
echo "To run the agent:"
echo "python labmonitor_agent.py"
