@echo off
title LabMonitor Agent Deployment
color 0A

echo ========================================
echo    LabMonitor Agent - Windows Setup
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.7+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo [INFO] Python found: 
python --version
echo.

:: Check if required packages are installed
echo [INFO] Checking required packages...
python -c "import requests, psutil" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages...
    pip install requests psutil
    if errorlevel 1 (
        echo [ERROR] Failed to install required packages!
        pause
        exit /b 1
    )
    echo [SUCCESS] Packages installed successfully!
) else (
    echo [SUCCESS] Required packages already installed!
)
echo.

:: Check if agent script exists
if not exist "lab_agent_updated.py" (
    echo [ERROR] lab_agent_updated.py not found!
    echo Please make sure the agent script is in the same folder as this batch file.
    pause
    exit /b 1
)

:: Get admin computer IP
echo [INFO] Please enter the admin computer IP address:
echo Example: 192.168.1.100
set /p ADMIN_IP="Admin IP: "

:: Validate IP format (basic check)
echo %ADMIN_IP% | findstr /r "^[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*$" >nul
if errorlevel 1 (
    echo [ERROR] Invalid IP address format!
    pause
    exit /b 1
)

:: Test network connectivity
echo [INFO] Testing connection to admin computer...
ping -n 1 %ADMIN_IP% >nul
if errorlevel 1 (
    echo [WARNING] Cannot ping admin computer. This might be normal if ping is blocked.
    echo [INFO] Continuing anyway...
) else (
    echo [SUCCESS] Network connectivity confirmed!
)
echo.

:: Create configuration file
echo [INFO] Creating configuration file...
echo {> lab_agent_config.json
echo   "BACKEND_URL": "http://%ADMIN_IP%:4000/api",>> lab_agent_config.json
echo   "LAB_NAME": "Computer Lab">> lab_agent_config.json
echo }>> lab_agent_config.json

echo [SUCCESS] Configuration created!
echo.

:: Start the agent
echo [INFO] Starting LabMonitor Agent...
echo [INFO] Press Ctrl+C to stop the agent
echo.
echo ========================================
echo    Agent is starting...
echo ========================================
echo.

python lab_agent_updated.py

echo.
echo [INFO] Agent stopped.
pause 