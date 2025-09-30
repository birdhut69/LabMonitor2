# LabMonitor Agent - Windows Test Runner (PowerShell)
# This script provides easy testing and management of the LabMonitor agent

param(
    [switch]$AutoInstall,
    [switch]$QuickTest,
    [switch]$FullTest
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
    Write-Host "========================================" -ForegroundColor Blue
    Write-Host "  LabMonitor Agent - Test Runner" -ForegroundColor Blue
    Write-Host "========================================" -ForegroundColor Blue
    Write-Host ""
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
        return $true
    }
    catch {
        Write-Error "Failed to install Python dependencies: $($_.Exception.Message)"
        return $false
    }
}

# Run basic agent test
function Test-BasicAgent {
    Write-Status "Running basic agent test..."
    try {
        python lab_agent.py --test
        return $true
    }
    catch {
        Write-Error "Basic agent test failed: $($_.Exception.Message)"
        return $false
    }
}

# Run comprehensive test suite
function Test-ComprehensiveSuite {
    Write-Status "Running comprehensive test suite..."
    try {
        python test_agent.py
        return $true
    }
    catch {
        Write-Error "Comprehensive test failed: $($_.Exception.Message)"
        return $false
    }
}

# Start agent in background
function Start-Agent {
    Write-Status "Starting agent in test mode..."
    try {
        Start-Process python -ArgumentList "lab_agent.py" -WindowStyle Hidden
        Write-Status "Agent started in background"
        return $true
    }
    catch {
        Write-Error "Failed to start agent: $($_.Exception.Message)"
        return $false
    }
}

# Stop agent
function Stop-Agent {
    Write-Status "Stopping agent..."
    try {
        Get-Process python -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle -like "*LabMonitor*"} | Stop-Process -Force
        Write-Status "Agent stopped"
        return $true
    }
    catch {
        Write-Error "Failed to stop agent: $($_.Exception.Message)"
        return $false
    }
}

# Check agent status
function Get-AgentStatus {
    Write-Status "Checking agent status..."
    try {
        $processes = Get-Process python -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle -like "*LabMonitor*"}
        if ($processes) {
            Write-Status "Agent is running:"
            $processes | Format-Table Id, ProcessName, StartTime
        } else {
            Write-Warning "Agent is not running"
        }
    }
    catch {
        Write-Error "Failed to check agent status: $($_.Exception.Message)"
    }
}

# View logs
function Show-Logs {
    Write-Status "Checking for log files..."
    $logPath = "logs\agent.log"
    if (Test-Path $logPath) {
        Write-Status "Found agent log file:"
        Get-Content $logPath -Tail 20
    } else {
        Write-Warning "No log file found. Agent may not have run yet."
    }
}

# Run performance test
function Test-Performance {
    Write-Status "Running performance test..."
    try {
        $script = @"
import psutil
import time
from lab_agent import check_system_resources, should_throttle_operations

print('Performance Test Results:')
for i in range(5):
    resources = check_system_resources()
    throttle = should_throttle_operations()
    print(f'CPU: {resources["cpu_percent"]}%, Memory: {resources["memory_percent"]}%, Throttle: {throttle}')
    time.sleep(2)
"@
        python -c $script
    }
    catch {
        Write-Error "Performance test failed: $($_.Exception.Message)"
    }
}

# Run network test
function Test-Network {
    Write-Status "Running network test..."
    try {
        $script = @"
from lab_agent import discover_backend_server, check_backend_connection

print('Network Test Results:')
backend = discover_backend_server()
print(f'Discovered backend: {backend}')
status = check_backend_connection()
print(f'Connection status: {status}')
"@
        python -c $script
    }
    catch {
        Write-Error "Network test failed: $($_.Exception.Message)"
    }
}

# Run exam mode test
function Test-ExamMode {
    Write-Warning "This will enable exam mode for 30 seconds!"
    $confirm = Read-Host "Continue? (y/n)"
    if ($confirm -eq 'y' -or $confirm -eq 'Y') {
        Write-Status "Running exam mode test..."
        try {
            $script = @"
from lab_agent import start_exam_mode, stop_exam_mode
import time

print('Starting exam mode...')
start_exam_mode({'duration': 30, 'strict': True})
print('Exam mode active for 30 seconds...')
time.sleep(30)
print('Stopping exam mode...')
stop_exam_mode({})
print('Exam mode test completed!')
"@
            python -c $script
        }
        catch {
            Write-Error "Exam mode test failed: $($_.Exception.Message)"
        }
    }
}

# Main menu function
function Show-Menu {
    Write-Header
    Write-Host "Select an option:" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Install Dependencies" -ForegroundColor White
    Write-Host "2. Run Basic Agent Test" -ForegroundColor White
    Write-Host "3. Run Comprehensive Test Suite" -ForegroundColor White
    Write-Host "4. Start Agent in Test Mode" -ForegroundColor White
    Write-Host "5. Stop Agent" -ForegroundColor White
    Write-Host "6. Check Agent Status" -ForegroundColor White
    Write-Host "7. View Logs" -ForegroundColor White
    Write-Host "8. Performance Test" -ForegroundColor White
    Write-Host "9. Network Test" -ForegroundColor White
    Write-Host "10. Exam Mode Test" -ForegroundColor White
    Write-Host "11. Exit" -ForegroundColor White
    Write-Host ""
}

# Main execution
if ($AutoInstall) {
    Write-Header
    if (Test-PythonInstallation) {
        Install-PythonDependencies
    }
    exit
}

if ($QuickTest) {
    Write-Header
    if (Test-PythonInstallation) {
        Install-PythonDependencies
        Test-BasicAgent
    }
    exit
}

if ($FullTest) {
    Write-Header
    if (Test-PythonInstallation) {
        Install-PythonDependencies
        Test-ComprehensiveSuite
    }
    exit
}

# Interactive menu
do {
    Show-Menu
    $choice = Read-Host "Enter your choice (1-11)"
    
    switch ($choice) {
        "1" { 
            if (Test-PythonInstallation) {
                Install-PythonDependencies
            }
        }
        "2" { Test-BasicAgent }
        "3" { Test-ComprehensiveSuite }
        "4" { Start-Agent }
        "5" { Stop-Agent }
        "6" { Get-AgentStatus }
        "7" { Show-Logs }
        "8" { Test-Performance }
        "9" { Test-Network }
        "10" { Test-ExamMode }
        "11" { 
            Write-Status "Exiting test runner..."
            exit 
        }
        default { Write-Warning "Invalid choice. Please try again." }
    }
    
    if ($choice -ne "11") {
        Write-Host ""
        Read-Host "Press Enter to continue"
    }
} while ($choice -ne "11") 