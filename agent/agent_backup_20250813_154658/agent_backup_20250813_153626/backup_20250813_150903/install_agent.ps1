# LabMonitor Agent Installation Script for Windows (PowerShell)
# This script installs the LabMonitor agent with automatic startup and admin privileges

param(
    [Parameter(Mandatory=$true)]
    [string]$BackendUrl,
    
    [Parameter(Mandatory=$true)]
    [string]$LabName,
    
    [Parameter(Mandatory=$false)]
    [string]$AgentDir = "C:\Program Files\LabMonitor"
)

# Set execution policy to allow script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force

# Function to write colored output
function Write-Status {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

function Write-Header {
    Write-Host "=================================" -ForegroundColor Blue
    Write-Host "  LabMonitor Agent Installer" -ForegroundColor Blue
    Write-Host "=================================" -ForegroundColor Blue
    Write-Host ""
}

# Check for admin privileges
function Test-AdminPrivileges {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Check if Python is installed
function Test-PythonInstallation {
    try {
        $pythonVersion = python --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Status "Python found: $pythonVersion"
            return $true
        }
    }
    catch {
        Write-Error "Python is not installed or not in PATH"
        Write-Host "Please install Python 3.7+ from https://python.org" -ForegroundColor Yellow
        return $false
    }
    return $false
}

# Install Python dependencies
function Install-PythonDependencies {
    Write-Status "Installing Python dependencies..."
    try {
        python -m pip install --upgrade pip
        python -m pip install requests psutil websocket-client pillow
        Write-Status "Python dependencies installed successfully"
    }
    catch {
        Write-Error "Failed to install Python dependencies: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Create agent directory and files
function New-AgentDirectory {
    Write-Status "Creating agent directory..."
    try {
        if (!(Test-Path $AgentDir)) {
            New-Item -ItemType Directory -Path $AgentDir -Force | Out-Null
        }
        if (!(Test-Path "$AgentDir\logs")) {
            New-Item -ItemType Directory -Path "$AgentDir\logs" -Force | Out-Null
        }
        Write-Status "Agent directory created: $AgentDir"
    }
    catch {
        Write-Error "Failed to create agent directory: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Copy agent files
function Copy-AgentFiles {
    Write-Status "Copying agent files..."
    try {
        Copy-Item "lab_agent_updated.py" "$AgentDir\labmonitor-agent.py" -Force
        Write-Status "Agent script copied successfully"
    }
    catch {
        Write-Error "Failed to copy agent files: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Create configuration file
function New-ConfigurationFile {
    Write-Status "Creating configuration file..."
    try {
        $config = @{
            BACKEND_URL = $BackendUrl
            LAB_NAME = $LabName
            REPORT_INTERVAL = 30
            COMMAND_POLL_INTERVAL = 5
            LOG_LEVEL = "INFO"
            RETRY_ATTEMPTS = 3
            RETRY_DELAY = 2
            AUTO_START = $true
            UPDATE_CHECK = $true
            MAX_CPU_PERCENT = 80
            MAX_MEMORY_PERCENT = 85
            SCREEN_VIEWING_INTERVAL = 5000
            EXAM_MONITORING_INTERVAL = 10
            PROCESS_SCAN_LIMIT = 100
            ENABLE_RESOURCE_PROTECTION = $true
        }
        
        $config | ConvertTo-Json -Depth 10 | Out-File "$AgentDir\lab_agent_config.json" -Encoding UTF8
        Write-Status "Configuration file created successfully"
    }
    catch {
        Write-Error "Failed to create configuration file: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Create Windows service
function New-WindowsService {
    Write-Status "Creating Windows service..."
    try {
        $serviceName = "LabMonitorAgent"
        $serviceExists = Get-Service -Name $serviceName -ErrorAction SilentlyContinue
        
        if ($serviceExists) {
            Write-Warning "Service $serviceName already exists. Removing..."
            Stop-Service $serviceName -Force -ErrorAction SilentlyContinue
            Remove-Service $serviceName -Force
        }
        
        # Create service using sc.exe
        $binPath = "`"$AgentDir\labmonitor-agent.py`""
        $result = sc.exe create $serviceName binPath= $binPath start= auto DisplayName= "LabMonitor Agent"
        
        if ($LASTEXITCODE -eq 0) {
            Write-Status "Windows service created successfully"
        } else {
            Write-Warning "Failed to create Windows service, will use startup script instead"
        }
    }
    catch {
        Write-Warning "Failed to create Windows service: $($_.Exception.Message)"
    }
}

# Create startup script
function New-StartupScript {
    Write-Status "Creating startup script..."
    try {
        $startupScript = @"
@echo off
REM LabMonitor Agent Startup Script

set AGENT_DIR=$AgentDir
set AGENT_SCRIPT=%AGENT_DIR%\labmonitor-agent.py
set LOG_FILE=%AGENT_DIR%\logs\agent.log

REM Create log directory if it doesn't exist
if not exist "%AGENT_DIR%\logs" mkdir "%AGENT_DIR%\logs"

REM Check if agent is already running
tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *labmonitor-agent*" 2>NUL | find /I /N "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo %date% %time% - Agent is already running >> "%LOG_FILE%"
    exit /b 0
)

REM Start the agent
echo %date% %time% - Starting LabMonitor Agent... >> "%LOG_FILE%"
cd /d "%AGENT_DIR%"
python "%AGENT_SCRIPT%" >> "%LOG_FILE%" 2>&1
"@
        
        $startupScript | Out-File "$AgentDir\start_agent.bat" -Encoding ASCII
        Write-Status "Startup script created successfully"
    }
    catch {
        Write-Error "Failed to create startup script: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Create VBS wrapper for silent execution
function New-VBSWrapper {
    Write-Status "Creating VBS wrapper for silent execution..."
    try {
        $vbsScript = @"
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run """$AgentDir\start_agent.bat""", 0, False
"@
        
        $vbsScript | Out-File "$AgentDir\start_agent.vbs" -Encoding ASCII
        Write-Status "VBS wrapper created successfully"
    }
    catch {
        Write-Error "Failed to create VBS wrapper: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Add to Windows startup
function Add-StartupEntry {
    Write-Status "Adding to Windows startup..."
    try {
        $startupPath = "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
        $startupValue = "wscript.exe `"$AgentDir\start_agent.vbs`""
        
        Set-ItemProperty -Path $startupPath -Name "LabMonitorAgent" -Value $startupValue -Type String
        Write-Status "Startup entry added successfully"
    }
    catch {
        Write-Error "Failed to add startup entry: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Create uninstall script
function New-UninstallScript {
    Write-Status "Creating uninstall script..."
    try {
        $uninstallScript = @"
@echo off
REM LabMonitor Agent Uninstall Script

echo [INFO] Stopping LabMonitor Agent...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *labmonitor-agent*" 2>NUL

echo [INFO] Removing from startup...
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /f 2>NUL

echo [INFO] Removing Windows service...
sc delete "LabMonitorAgent" 2>NUL

echo [INFO] Removing agent directory...
rmdir /s /q "$AgentDir" 2>NUL

echo [INFO] LabMonitor Agent has been uninstalled
pause
"@
        
        $uninstallScript | Out-File "$AgentDir\uninstall.bat" -Encoding ASCII
        Write-Status "Uninstall script created successfully"
    }
    catch {
        Write-Error "Failed to create uninstall script: $($_.Exception.Message)"
        return $false
    }
    return $true
}

# Set file permissions
function Set-FilePermissions {
    Write-Status "Setting file permissions..."
    try {
        $acl = Get-Acl $AgentDir
        $accessRule = New-Object System.Security.AccessControl.FileSystemAccessRule("SYSTEM", "FullControl", "ContainerInherit,ObjectInherit", "None", "Allow")
        $acl.SetAccessRule($accessRule)
        $accessRule = New-Object System.Security.AccessControl.FileSystemAccessRule("Administrators", "FullControl", "ContainerInherit,ObjectInherit", "None", "Allow")
        $acl.SetAccessRule($accessRule)
        Set-Acl $AgentDir $acl
        Write-Status "File permissions set successfully"
    }
    catch {
        Write-Warning "Failed to set file permissions: $($_.Exception.Message)"
    }
}

# Test installation
function Test-Installation {
    Write-Status "Testing installation..."
    $success = $true
    
    if (!(Test-Path "$AgentDir\labmonitor-agent.py")) {
        Write-Error "Agent script not found"
        $success = $false
    }
    
    if (!(Test-Path "$AgentDir\lab_agent_config.json")) {
        Write-Error "Configuration file not found"
        $success = $false
    }
    
    if ($success) {
        Write-Status "Installation test passed"
    }
    
    return $success
}

# Main installation function
function Install-LabMonitorAgent {
    Write-Header
    
    # Check admin privileges
    if (!(Test-AdminPrivileges)) {
        Write-Error "This script must be run as Administrator"
        Write-Host "Please right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
        return $false
    }
    
    # Check Python installation
    if (!(Test-PythonInstallation)) {
        return $false
    }
    
    # Install dependencies
    if (!(Install-PythonDependencies)) {
        return $false
    }
    
    # Create agent directory
    if (!(New-AgentDirectory)) {
        return $false
    }
    
    # Copy agent files
    if (!(Copy-AgentFiles)) {
        return $false
    }
    
    # Create configuration file
    if (!(New-ConfigurationFile)) {
        return $false
    }
    
    # Create Windows service
    New-WindowsService
    
    # Create startup script
    if (!(New-StartupScript)) {
        return $false
    }
    
    # Create VBS wrapper
    if (!(New-VBSWrapper)) {
        return $false
    }
    
    # Add to startup
    if (!(Add-StartupEntry)) {
        return $false
    }
    
    # Create uninstall script
    if (!(New-UninstallScript)) {
        return $false
    }
    
    # Set file permissions
    Set-FilePermissions
    
    # Test installation
    if (!(Test-Installation)) {
        return $false
    }
    
    Write-Host ""
    Write-Status "Installation completed successfully!"
    Write-Host ""
    Write-Status "Agent will start automatically on boot"
    Write-Status "Agent directory: $AgentDir"
    Write-Status "Logs: $AgentDir\logs\"
    Write-Status "Configuration: $AgentDir\lab_agent_config.json"
    Write-Host ""
    Write-Status "To start the agent now, run:"
    Write-Host "  `"$AgentDir\start_agent.bat`"" -ForegroundColor Cyan
    Write-Host ""
    Write-Status "To check if agent is running:"
    Write-Host "  tasklist /FI `"IMAGENAME eq python.exe`" /FI `"WINDOWTITLE eq *labmonitor-agent*`"" -ForegroundColor Cyan
    Write-Host ""
    Write-Status "To uninstall, run: $AgentDir\uninstall.bat"
    Write-Host ""
    
    return $true
}

# Run installation if script is executed directly
if ($MyInvocation.InvocationName -ne '.') {
    Install-LabMonitorAgent
} 