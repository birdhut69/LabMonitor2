@echo off
REM LabMonitor Agent Installation Script for Windows
REM This script installs the LabMonitor agent with automatic startup and admin privileges

setlocal enabledelayedexpansion

REM Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] This script must be run as Administrator
    echo Please right-click and select "Run as Administrator"
    pause
    exit /b 1
)

REM Configuration
set AGENT_NAME=labmonitor-agent
set AGENT_DIR=C:\Program Files\LabMonitor
set SERVICE_NAME=LabMonitorAgent
set BACKEND_URL=
set LAB_NAME=

echo ================================
echo   LabMonitor Agent Installer
echo ================================
echo.

REM Get configuration from user
set /p BACKEND_URL="Enter LabMonitor Backend URL (e.g., http://192.168.1.100:4000/api): "
set /p LAB_NAME="Enter Lab Name (e.g., Computer Lab 1): "

if "%BACKEND_URL%"=="" (
    echo [ERROR] Backend URL is required
    pause
    exit /b 1
)

if "%LAB_NAME%"=="" (
    echo [ERROR] Lab Name is required
    pause
    exit /b 1
)

echo.
echo [INFO] Installing LabMonitor Agent...

REM Create agent directory
echo [INFO] Creating agent directory...
if not exist "%AGENT_DIR%" mkdir "%AGENT_DIR%"
if not exist "%AGENT_DIR%\logs" mkdir "%AGENT_DIR%\logs"

REM Copy agent script
echo [INFO] Copying agent files...
copy "lab_agent_updated.py" "%AGENT_DIR%\%AGENT_NAME%.py" >nul

REM Create configuration file
echo [INFO] Creating configuration file...
(
echo {
echo     "BACKEND_URL": "%BACKEND_URL%",
echo     "LAB_NAME": "%LAB_NAME%",
echo     "REPORT_INTERVAL": 30,
echo     "COMMAND_POLL_INTERVAL": 5,
echo     "LOG_LEVEL": "INFO",
echo     "RETRY_ATTEMPTS": 3,
echo     "RETRY_DELAY": 2,
echo     "AUTO_START": true,
echo     "UPDATE_CHECK": true,
echo     "MAX_CPU_PERCENT": 80,
echo     "MAX_MEMORY_PERCENT": 85,
echo     "SCREEN_VIEWING_INTERVAL": 5000,
echo     "EXAM_MONITORING_INTERVAL": 10,
echo     "PROCESS_SCAN_LIMIT": 100,
echo     "ENABLE_RESOURCE_PROTECTION": true
echo }
) > "%AGENT_DIR%\lab_agent_config.json"

REM Check if Python is installed
echo [INFO] Checking Python installation...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

REM Install Python dependencies
echo [INFO] Installing Python dependencies...
pip install --upgrade pip >nul 2>&1
pip install requests psutil websocket-client pillow >nul 2>&1

REM Create Windows Service
echo [INFO] Creating Windows service...
sc create "%SERVICE_NAME%" binPath= "\"%AGENT_DIR%\%AGENT_NAME%.py\"" start= auto DisplayName= "LabMonitor Agent" >nul 2>&1

REM Create startup script
echo [INFO] Creating startup script...
(
echo @echo off
echo REM LabMonitor Agent Startup Script
echo.
echo set AGENT_DIR=%AGENT_DIR%
echo set AGENT_SCRIPT=%%AGENT_DIR%%\%AGENT_NAME%.py
echo set LOG_FILE=%%AGENT_DIR%%\logs\agent.log
echo.
echo REM Create log directory if it doesn't exist
echo if not exist "%%AGENT_DIR%%\logs" mkdir "%%AGENT_DIR%%\logs"
echo.
echo REM Check if agent is already running
echo tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *%AGENT_NAME%*" 2^>NUL ^| find /I /N "python.exe"^>NUL
echo if "%%ERRORLEVEL%%"=="0" ^(
echo     echo %%date%% %%time%% - Agent is already running ^>^> "%%LOG_FILE%%"
echo     exit /b 0
echo ^)
echo.
echo REM Start the agent
echo echo %%date%% %%time%% - Starting LabMonitor Agent... ^>^> "%%LOG_FILE%%"
echo cd /d "%%AGENT_DIR%%"
echo python "%%AGENT_SCRIPT%%" ^>^> "%%LOG_FILE%%" 2^>^&1
) > "%AGENT_DIR%\start_agent.bat"

REM Create VBS script for silent execution
echo [INFO] Creating VBS wrapper for silent execution...
(
echo Set WshShell = CreateObject^("WScript.Shell"^)
echo WshShell.Run """%AGENT_DIR%\start_agent.bat""", 0, False
) > "%AGENT_DIR%\start_agent.vbs"

REM Add to startup registry
echo [INFO] Adding to Windows startup...
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /t REG_SZ /d "wscript.exe \"%AGENT_DIR%\start_agent.vbs\"" /f >nul 2>&1

REM Create uninstall script
echo [INFO] Creating uninstall script...
(
echo @echo off
echo REM LabMonitor Agent Uninstall Script
echo.
echo echo [INFO] Stopping LabMonitor Agent...
echo taskkill /F /IM python.exe /FI "WINDOWTITLE eq *%AGENT_NAME%*" 2^>NUL
echo.
echo echo [INFO] Removing from startup...
echo reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "LabMonitorAgent" /f 2^>NUL
echo.
echo echo [INFO] Removing Windows service...
echo sc delete "%SERVICE_NAME%" 2^>NUL
echo.
echo echo [INFO] Removing agent directory...
echo rmdir /s /q "%AGENT_DIR%" 2^>NUL
echo.
echo echo [INFO] LabMonitor Agent has been uninstalled
echo pause
) > "%AGENT_DIR%\uninstall.bat"

REM Set file permissions
echo [INFO] Setting file permissions...
icacls "%AGENT_DIR%" /grant "SYSTEM:(OI)(CI)F" /T >nul 2>&1
icacls "%AGENT_DIR%" /grant "Administrators:(OI)(CI)F" /T >nul 2>&1

REM Test installation
echo [INFO] Testing installation...
if exist "%AGENT_DIR%\%AGENT_NAME%.py" (
    echo [INFO] Agent script found successfully
) else (
    echo [ERROR] Agent script not found
    pause
    exit /b 1
)

if exist "%AGENT_DIR%\lab_agent_config.json" (
    echo [INFO] Configuration file created successfully
) else (
    echo [ERROR] Configuration file not found
    pause
    exit /b 1
)

echo.
echo [INFO] Installation completed successfully!
echo.
echo [INFO] Agent will start automatically on boot
echo [INFO] Agent directory: %AGENT_DIR%
echo [INFO] Logs: %AGENT_DIR%\logs\
echo [INFO] Configuration: %AGENT_DIR%\lab_agent_config.json
echo.
echo [INFO] To start the agent now, run:
echo   "%AGENT_DIR%\start_agent.bat"
echo.
echo [INFO] To check if agent is running:
echo   tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *%AGENT_NAME%*"
echo.
echo [INFO] To uninstall, run: %AGENT_DIR%\uninstall.bat
echo.
pause 