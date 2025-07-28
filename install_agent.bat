@echo off
REM LabMonitor Agent v2.0 Installation Script for Windows
REM This script installs and configures the enhanced LabMonitor agent on Windows

echo 🚀 LabMonitor Agent v2.0 Installation
echo ======================================

REM Check if Python is installed
echo [INFO] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo [INFO] Please install Python 3.7 or higher from https://python.org
    pause
    exit /b 1
)

python --version
echo [INFO] Python found

REM Check Python version
python -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.7 or higher is required
    pause
    exit /b 1
)

REM Install Python dependencies
echo [INFO] Installing Python dependencies...
python -m pip install --upgrade pip
python -m pip install psutil requests urllib3

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [INFO] Dependencies installed successfully

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "logs" mkdir logs
if not exist "backups" mkdir backups
if not exist "config" mkdir config

echo [INFO] Directories created

REM Setup configuration
echo [INFO] Setting up configuration...
if not exist "agent_config.json" (
    echo [WARNING] Configuration file not found, creating default...
    
    echo {> agent_config.json
    echo   "agent_info": {>> agent_config.json
    echo     "version": "2.0",>> agent_config.json
    echo     "name": "LabMonitor Agent",>> agent_config.json
    echo     "description": "Enhanced monitoring and control agent for college lab PCs">> agent_config.json
    echo   },>> agent_config.json
    echo   "server": {>> agent_config.json
    echo     "heartbeat_interval": 10,>> agent_config.json
    echo     "metrics_interval": 30,>> agent_config.json
    echo     "security_audit_interval": 300,>> agent_config.json
    echo     "max_retries": 3,>> agent_config.json
    echo     "retry_delay": 5,>> agent_config.json
    echo     "timeout": 15>> agent_config.json
    echo   },>> agent_config.json
    echo   "logging": {>> agent_config.json
    echo     "log_level": "INFO",>> agent_config.json
    echo     "max_log_size": 10485760,>> agent_config.json
    echo     "backup_count": 5,>> agent_config.json
    echo     "log_directory": "logs">> agent_config.json
    echo   },>> agent_config.json
    echo   "monitoring": {>> agent_config.json
    echo     "enable_security_audit": true,>> agent_config.json
    echo     "enable_performance_tracking": true,>> agent_config.json
    echo     "enable_process_monitoring": true,>> agent_config.json
    echo     "enable_network_monitoring": true,>> agent_config.json
    echo     "enable_usb_monitoring": true,>> agent_config.json
    echo     "max_metrics_history": 1000,>> agent_config.json
    echo     "max_command_history": 100>> agent_config.json
    echo   },>> agent_config.json
    echo   "security": {>> agent_config.json
    echo     "allowed_commands": [>> agent_config.json
    echo       "lock",>> agent_config.json
    echo       "shutdown",>> agent_config.json
    echo       "restart",>> agent_config.json
    echo       "block_websites",>> agent_config.json
    echo       "block_processes",>> agent_config.json
    echo       "show_message",>> agent_config.json
    echo       "start_exam_mode",>> agent_config.json
    echo       "stop_exam_mode",>> agent_config.json
    echo       "start_screen_sharing",>> agent_config.json
    echo       "stop_screen_sharing",>> agent_config.json
    echo       "security_audit",>> agent_config.json
    echo       "update_agent",>> agent_config.json
    echo       "backup_data",>> agent_config.json
    echo       "restore_data">> agent_config.json
    echo     ],>> agent_config.json
    echo     "suspicious_process_keywords": [>> agent_config.json
    echo       "keylogger",>> agent_config.json
    echo       "spyware",>> agent_config.json
    echo       "hack",>> agent_config.json
    echo       "crack",>> agent_config.json
    echo       "cheat",>> agent_config.json
    echo       "bypass">> agent_config.json
    echo     ],>> agent_config.json
    echo     "blocked_websites_default": [>> agent_config.json
    echo       "facebook.com",>> agent_config.json
    echo       "twitter.com",>> agent_config.json
    echo       "instagram.com",>> agent_config.json
    echo       "youtube.com",>> agent_config.json
    echo       "netflix.com">> agent_config.json
    echo     ],>> agent_config.json
    echo     "blocked_processes_default": [>> agent_config.json
    echo       "chrome.exe",>> agent_config.json
    echo       "firefox.exe",>> agent_config.json
    echo       "msedge.exe",>> agent_config.json
    echo       "discord.exe",>> agent_config.json
    echo       "steam.exe">> agent_config.json
    echo     ]>> agent_config.json
    echo   },>> agent_config.json
    echo   "exam_mode": {>> agent_config.json
    echo     "default_settings": {>> agent_config.json
    echo       "block_internet": true,>> agent_config.json
    echo       "disable_printing": true,>> agent_config.json
    echo       "disable_usb": true,>> agent_config.json
    echo       "lock_screens": false,>> agent_config.json
    echo       "disable_task_manager": true,>> agent_config.json
    echo       "disable_alt_tab": false,>> agent_config.json
    echo       "monitor_screens": false,>> agent_config.json
    echo       "prevent_screenshot": false,>> agent_config.json
    echo       "disable_right_click": false>> agent_config.json
    echo     }>> agent_config.json
    echo   },>> agent_config.json
    echo   "performance": {>> agent_config.json
    echo     "cpu_threshold_warning": 80,>> agent_config.json
    echo     "cpu_threshold_critical": 95,>> agent_config.json
    echo     "memory_threshold_warning": 85,>> agent_config.json
    echo     "memory_threshold_critical": 95,>> agent_config.json
    echo     "disk_threshold_warning": 90,>> agent_config.json
    echo     "disk_threshold_critical": 95>> agent_config.json
    echo   },>> agent_config.json
    echo   "backup": {>> agent_config.json
    echo     "auto_backup_interval": 86400,>> agent_config.json
    echo     "backup_retention_days": 7,>> agent_config.json
    echo     "backup_directory": "backups">> agent_config.json
    echo   },>> agent_config.json
    echo   "notifications": {>> agent_config.json
    echo     "enable_desktop_notifications": true,>> agent_config.json
    echo     "enable_sound_alerts": false,>> agent_config.json
    echo     "notification_timeout": 5000>> agent_config.json
    echo   },>> agent_config.json
    echo   "advanced": {>> agent_config.json
    echo     "enable_ssl_verification": false,>> agent_config.json
    echo     "enable_proxy": false,>> agent_config.json
    echo     "proxy_url": "",>> agent_config.json
    echo     "enable_debug_mode": false,>> agent_config.json
    echo     "enable_verbose_logging": false>> agent_config.json
    echo   }>> agent_config.json
    echo }>> agent_config.json
    
    echo [INFO] Default configuration created
) else (
    echo [INFO] Configuration file already exists
)

REM Create Windows service (if running as administrator)
echo [INFO] Creating Windows service...
sc query labmonitor-agent >nul 2>&1
if errorlevel 1 (
    echo [INFO] Creating Windows service for LabMonitor Agent...
    
    REM Create service batch file
    echo @echo off > install_service.bat
    echo sc create "LabMonitor Agent" binPath= "python %CD%\lab_agent_v2.py %%SERVER_URL%% %%DEVICE_NAME%% %%LAB_NAME%%" start= auto >> install_service.bat
    echo sc description "LabMonitor Agent" "LabMonitor Agent for PC monitoring and control" >> install_service.bat
    echo sc start "LabMonitor Agent" >> install_service.bat
    echo echo Service installed and started >> install_service.bat
    echo pause >> install_service.bat
    
    echo [INFO] Service installation script created: install_service.bat
    echo [INFO] Run install_service.bat as Administrator to install the service
) else (
    echo [INFO] Windows service already exists
)

REM Create startup script
echo [INFO] Creating startup script...
echo @echo off > start_agent.bat
echo REM LabMonitor Agent Startup Script >> start_agent.bat
echo. >> start_agent.bat
echo REM Configuration >> start_agent.bat
echo set SERVER_URL=%%SERVER_URL%% >> start_agent.bat
echo if "%%SERVER_URL%%"=="" set SERVER_URL=http://localhost:4000 >> start_agent.bat
echo set DEVICE_NAME=%%DEVICE_NAME%% >> start_agent.bat
echo if "%%DEVICE_NAME%%"=="" set DEVICE_NAME=%%COMPUTERNAME%% >> start_agent.bat
echo set LAB_NAME=%%LAB_NAME%% >> start_agent.bat
echo if "%%LAB_NAME%%"=="" set LAB_NAME=Default-Lab >> start_agent.bat
echo. >> start_agent.bat
echo REM Change to script directory >> start_agent.bat
echo cd /d "%%~dp0" >> start_agent.bat
echo. >> start_agent.bat
echo REM Start the agent >> start_agent.bat
echo echo Starting LabMonitor Agent... >> start_agent.bat
echo echo Server: %%SERVER_URL%% >> start_agent.bat
echo echo Device: %%DEVICE_NAME%% >> start_agent.bat
echo echo Lab: %%LAB_NAME%% >> start_agent.bat
echo. >> start_agent.bat
echo python lab_agent_v2.py "%%SERVER_URL%%" "%%DEVICE_NAME%%" "%%LAB_NAME%%" >> start_agent.bat

echo [INFO] Startup script created: start_agent.bat

REM Test installation
echo [INFO] Testing installation...

REM Test Python imports
python -c "import psutil, requests, urllib3; print('All dependencies imported successfully')"
if errorlevel 1 (
    echo [ERROR] Dependencies test failed
    pause
    exit /b 1
)

REM Test agent file
if exist "lab_agent_v2.py" (
    echo [INFO] Agent file test passed
) else (
    echo [ERROR] Agent file (lab_agent_v2.py) not found
    pause
    exit /b 1
)

echo [INFO] Installation test completed successfully

echo.
echo [HEADER] Installation Completed Successfully!
echo.
echo [INFO] Next steps:
echo 1. Configure your server URL, device name, and lab name
echo 2. Run: start_agent.bat
echo 3. Or set environment variables and run: python lab_agent_v2.py ^<server_url^> ^<device_name^> ^<lab_name^>
echo.
echo [INFO] Configuration file: agent_config.json
echo [INFO] Logs directory: logs\
echo [INFO] Backups directory: backups\
echo.
echo [INFO] For help: python lab_agent_v2.py --help
echo.
pause 