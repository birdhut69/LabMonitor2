@echo off
REM LabMonitor Agent - Windows Test Runner
REM This script provides easy testing and management of the LabMonitor agent

setlocal enabledelayedexpansion

echo ========================================
echo   LabMonitor Agent - Test Runner
echo ========================================
echo.

:menu
echo Select an option:
echo.
echo 1. Install Dependencies
echo 2. Run Basic Agent Test
echo 3. Run Comprehensive Test Suite
echo 4. Test Individual Features
echo 5. Start Agent in Test Mode
echo 6. Stop Agent
echo 7. Check Agent Status
echo 8. View Logs
echo 9. Performance Test
echo 10. Network Test
echo 11. Exam Mode Test
echo 12. Exit
echo.
set /p choice="Enter your choice (1-12): "

if "%choice%"=="1" goto install_deps
if "%choice%"=="2" goto basic_test
if "%choice%"=="3" goto comprehensive_test
if "%choice%"=="4" goto individual_tests
if "%choice%"=="5" goto start_agent
if "%choice%"=="6" goto stop_agent
if "%choice%"=="7" goto check_status
if "%choice%"=="8" goto view_logs
if "%choice%"=="9" goto performance_test
if "%choice%"=="10" goto network_test
if "%choice%"=="11" goto exam_test
if "%choice%"=="12" goto exit
goto menu

:install_deps
echo.
echo [INFO] Installing Python dependencies...
pip install requests psutil websocket-client pillow
echo [INFO] Dependencies installed successfully!
pause
goto menu

:basic_test
echo.
echo [INFO] Running basic agent test...
python lab_agent.py --test
pause
goto menu

:comprehensive_test
echo.
echo [INFO] Running comprehensive test suite...
python test_agent.py
pause
goto menu

:individual_tests
echo.
echo Select individual test:
echo 1. Auto-discovery test
echo 2. Command execution test
echo 3. Message test
echo 4. Back to main menu
echo.
set /p test_choice="Enter test choice (1-4): "

if "%test_choice%"=="1" (
    echo [INFO] Running auto-discovery test...
    python test_auto_discovery.py
)
if "%test_choice%"=="2" (
    echo [INFO] Running command execution test...
    python test_command.py
)
if "%test_choice%"=="3" (
    echo [INFO] Running message test...
    python test_message.py
)
if "%test_choice%"=="4" goto menu
pause
goto individual_tests

:start_agent
echo.
echo [INFO] Starting agent in test mode...
start "LabMonitor Agent" python lab_agent.py
echo [INFO] Agent started in background!
pause
goto menu

:stop_agent
echo.
echo [INFO] Stopping agent...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *LabMonitor Agent*" 2>NUL
echo [INFO] Agent stopped!
pause
goto menu

:check_status
echo.
echo [INFO] Checking agent status...
tasklist /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *LabMonitor Agent*"
echo.
echo [INFO] Checking for agent processes...
tasklist /FI "IMAGENAME eq python.exe" | findstr "lab_agent"
pause
goto menu

:view_logs
echo.
echo [INFO] Checking for log files...
if exist "logs\agent.log" (
    echo [INFO] Found agent log file:
    type "logs\agent.log"
) else (
    echo [INFO] No log file found. Agent may not have run yet.
)
pause
goto menu

:performance_test
echo.
echo [INFO] Running performance test...
python -c "import psutil; import time; from lab_agent import check_system_resources, should_throttle_operations; print('Performance Test Results:'); [print(f'CPU: {check_system_resources()[\"cpu_percent\"]}%%, Memory: {check_system_resources()[\"memory_percent\"]}%%, Throttle: {should_throttle_operations()}') or time.sleep(2) for i in range(5)]"
pause
goto menu

:network_test
echo.
echo [INFO] Running network test...
python -c "from lab_agent import discover_backend_server, check_backend_connection; print('Network Test Results:'); backend = discover_backend_server(); print(f'Discovered backend: {backend}'); status = check_backend_connection(); print(f'Connection status: {status}')"
pause
goto menu

:exam_test
echo.
echo [INFO] Running exam mode test...
echo [WARNING] This will enable exam mode for 30 seconds!
set /p confirm="Continue? (y/n): "
if /i "%confirm%"=="y" (
    python -c "from lab_agent import start_exam_mode, stop_exam_mode; import time; print('Starting exam mode...'); start_exam_mode({'duration': 30, 'strict': True}); print('Exam mode active for 30 seconds...'); time.sleep(30); print('Stopping exam mode...'); stop_exam_mode({}); print('Exam mode test completed!')"
)
pause
goto menu

:exit
echo.
echo [INFO] Exiting test runner...
exit /b 0 