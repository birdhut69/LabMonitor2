@echo off
title LabMonitor - Offline Lab Deployment
color 0B

echo ========================================
echo    LabMonitor - Offline Lab Setup
echo ========================================
echo.

:: Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [INFO] Running with administrator privileges
) else (
    echo [WARNING] Not running as administrator
    echo Some features may require admin rights
)
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.7+ from the offline installer
    pause
    exit /b 1
)

echo [SUCCESS] Python found:
python --version
echo.

:: Install required packages (offline)
echo [INFO] Installing required packages...
pip install requests psutil
if errorlevel 1 (
    echo [ERROR] Failed to install packages!
    echo Please ensure you have the offline packages available
    pause
    exit /b 1
)
echo [SUCCESS] Packages installed!
echo.

:: Check if agent script exists
if not exist "lab_agent_updated.py" (
    echo [ERROR] lab_agent_updated.py not found!
    pause
    exit /b 1
)

:: Load offline lab configuration
if exist "offline_lab_config.json" (
    echo [INFO] Loading offline lab configuration...
    for /f "tokens=3 delims=:," %%a in ('findstr "admin_ip" offline_lab_config.json') do set ADMIN_IP=%%a
    set ADMIN_IP=%ADMIN_IP:"=%
    set ADMIN_IP=%ADMIN_IP: =%
    echo [INFO] Admin IP from config: %ADMIN_IP%
) else (
    echo [INFO] No config file found, manual input required
    set /p ADMIN_IP="Enter Admin Computer IP (e.g., 192.168.1.100): "
)

:: Validate IP
echo %ADMIN_IP% | findstr /r "^[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*$" >nul
if errorlevel 1 (
    echo [ERROR] Invalid IP address!
    pause
    exit /b 1
)

:: Test network connectivity
echo [INFO] Testing connection to admin computer...
ping -n 1 %ADMIN_IP% >nul
if errorlevel 1 (
    echo [WARNING] Cannot reach admin computer!
    echo Please check:
    echo - Admin computer is running
    echo - Network cables are connected
    echo - IP addresses are correct
    echo.
    set /p CONTINUE="Continue anyway? (y/n): "
    if /i not "%CONTINUE%"=="y" exit /b 1
) else (
    echo [SUCCESS] Network connectivity confirmed!
)
echo.

:: Create enhanced configuration
echo [INFO] Creating enhanced configuration...
(
echo {
echo   "BACKEND_URL": "http://%ADMIN_IP%:4000/api",
echo   "LAB_NAME": "Computer Lab",
echo   "OFFLINE_MODE": true,
echo   "AUTO_SYNC": true,
echo   "SYNC_INTERVAL": 30,
echo   "ENABLE_LOCAL_MONITORING": true,
echo   "ENABLE_OFFLINE_LOGGING": true,
echo   "SECURITY_FEATURES": {
echo     "EXAM_MODE_DEFAULTS": {
echo       "block_internet": true,
echo       "block_usb": true,
echo       "block_printing": true,
echo       "disable_task_manager": true,
echo       "disable_alt_tab": true,
echo       "prevent_screenshots": true,
echo       "disable_right_click": true,
echo       "prevent_logout": true
echo     }
echo   }
echo }
) > lab_agent_config.json

echo [SUCCESS] Configuration created!
echo.

:: Create startup script
echo [INFO] Creating startup script...
(
echo @echo off
echo title LabMonitor Agent
echo cd /d "%~dp0"
echo python lab_agent_updated.py
echo pause
) > start_agent.bat

echo [SUCCESS] Startup script created!
echo.

:: Create Windows service (optional)
echo [INFO] Creating Windows service for auto-start...
sc create "LabMonitorAgent" binPath= "%~dp0\start_agent.bat" start= auto >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Could not create Windows service
    echo Agent will need to be started manually
) else (
    echo [SUCCESS] Windows service created!
    echo Service name: LabMonitorAgent
)
echo.

:: Display configuration summary
echo ========================================
echo    Configuration Summary
echo ========================================
echo Admin Computer IP: %ADMIN_IP%
echo Backend URL: http://%ADMIN_IP%:4000/api
echo Offline Mode: Enabled
echo Auto Sync: Enabled
echo Local Monitoring: Enabled
echo Security Features: Enabled
echo.
echo Files Created:
echo - lab_agent_config.json
echo - start_agent.bat
echo - Windows Service: LabMonitorAgent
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