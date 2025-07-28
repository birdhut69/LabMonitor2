@echo off
REM LabMonitor Startup Script for Windows
REM This script starts both the backend and frontend servers

echo 🚀 Starting LabMonitor System...

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is not installed
    echo Please install Node.js ^>= 16.0.0
    pause
    exit /b 1
)

REM Check if npm is installed
npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ npm is not installed
    echo Please install npm
    pause
    exit /b 1
)

REM Install dependencies if needed
echo 📦 Installing dependencies...
call npm install

REM Create default admin user if it doesn't exist
echo 👤 Setting up default admin user...
cd backend
call npm run create-admin
cd ..

REM Start backend server
echo 🔧 Starting backend server...
start "LabMonitor Backend" cmd /k "cd backend && npm run dev"

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend server
echo 🎨 Starting frontend server...
start "LabMonitor Frontend" cmd /k "cd frontend && npm run dev"

echo ✅ LabMonitor is starting up...
echo 📱 Frontend: http://localhost:5173
echo 🔌 Backend: http://localhost:4000
echo 👤 Default admin: admin / admin123
echo.
echo Press any key to close this window...
pause >nul 