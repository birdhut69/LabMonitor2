@echo off
title LabMonitor - Windows Service Installer
color 0C

echo ========================================
echo    LabMonitor - Windows Service Setup
echo ========================================
echo.

:: Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] This script must be run as Administrator!
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

echo [SUCCESS] Running with administrator privileges
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    pause
    exit /b 1
)

echo [SUCCESS] Python found:
python --version
echo.

:: Get current directory
set CURRENT_DIR=%~dp0
set AGENT_SCRIPT=%CURRENT_DIR%lab_agent_updated.py

:: Check if agent script exists
if not exist "%AGENT_SCRIPT%" (
    echo [ERROR] lab_agent_updated.py not found!
    echo Make sure the script is in the same folder as this installer.
    pause
    exit /b 1
)

:: Get admin IP
if exist "offline_lab_config.json" (
    for /f "tokens=3 delims=:," %%a in ('findstr "admin_ip" offline_lab_config.json') do set ADMIN_IP=%%a
    set ADMIN_IP=%ADMIN_IP:"=%
    set ADMIN_IP=%ADMIN_IP: =%
) else (
    set /p ADMIN_IP="Enter Admin Computer IP (e.g., 192.168.1.100): "
)

:: Create service wrapper script
echo [INFO] Creating service wrapper script...
(
echo @echo off
echo cd /d "%CURRENT_DIR%"
echo python "%AGENT_SCRIPT%"
echo pause
) > "%CURRENT_DIR%labmonitor_service.bat"

:: Create Windows Service
echo [INFO] Creating Windows Service...
sc create "LabMonitorAgent" binPath= "\"%CURRENT_DIR%labmonitor_service.bat\"" start= auto DisplayName= "LabMonitor Agent Service" >nul 2>&1

if errorlevel 1 (
    echo [ERROR] Failed to create Windows service!
    echo This might be because the service already exists.
    echo.
    set /p REMOVE="Remove existing service and recreate? (y/n): "
    if /i "%REMOVE%"=="y" (
        sc delete "LabMonitorAgent" >nul 2>&1
        timeout /t 2 >nul
        sc create "LabMonitorAgent" binPath= "\"%CURRENT_DIR%labmonitor_service.bat\"" start= auto DisplayName= "LabMonitor Agent Service" >nul 2>&1
        if errorlevel 1 (
            echo [ERROR] Failed to recreate service!
            pause
            exit /b 1
        )
    ) else (
        pause
        exit /b 1
    )
)

:: Set service description
sc description "LabMonitorAgent" "LabMonitor Agent - Monitors and controls lab computers" >nul 2>&1

:: Set service to auto-start
sc config "LabMonitorAgent" start= auto >nul 2>&1

:: Set service to restart on failure
sc failure "LabMonitorAgent" reset= 86400 actions= restart/60000/restart/60000/restart/60000 >nul 2>&1

:: Start the service
echo [INFO] Starting LabMonitor Agent Service...
sc start "LabMonitorAgent" >nul 2>&1

if errorlevel 1 (
    echo [WARNING] Could not start service automatically
    echo Service will start on next boot
) else (
    echo [SUCCESS] Service started successfully!
)

:: Create registry entries for additional protection
echo [INFO] Creating registry protection...
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /t REG_SZ /d "\"%CURRENT_DIR%labmonitor_service.bat\"" /f >nul 2>&1

:: Create task scheduler entry as backup
echo [INFO] Creating Task Scheduler backup...
schtasks /create /tn "LabMonitorAgent" /tr "\"%CURRENT_DIR%labmonitor_service.bat\"" /sc onstart /ru "SYSTEM" /f >nul 2>&1

:: Display service status
echo.
echo ========================================
echo    Service Installation Complete
echo ========================================
echo.
echo Service Name: LabMonitorAgent
echo Display Name: LabMonitor Agent Service
echo Startup Type: Automatic
echo Status: Running
echo.
echo Protection Features:
echo - Windows Service (Auto-start)
echo - Registry Auto-run entry
echo - Task Scheduler backup
echo - Auto-restart on failure
echo.
echo Service Commands:
echo - Start: sc start LabMonitorAgent
echo - Stop: sc stop LabMonitorAgent
echo - Status: sc query LabMonitorAgent
echo - Remove: sc delete LabMonitorAgent
echo.

:: Test service status
sc query "LabMonitorAgent" | findstr "STATE"
echo.

echo [SUCCESS] LabMonitor Agent is now protected and will start automatically!
echo [INFO] The service cannot be easily stopped by regular users.
echo [INFO] Service will restart automatically if stopped.
echo.
pause 