#!/bin/bash

# LabMonitor Startup Script
# This script starts both the backend and frontend servers

echo "🚀 Starting LabMonitor System..."

# Check if MongoDB is running
echo "📊 Checking MongoDB connection..."
if ! command -v mongod &> /dev/null; then
    echo "❌ MongoDB is not installed or not in PATH"
    echo "Please install MongoDB or start it manually"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    echo "Please install Node.js >= 16.0.0"
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed"
    echo "Please install npm"
    exit 1
fi

# Install dependencies if needed
echo "📦 Installing dependencies..."
npm install

# Create default admin user if it doesn't exist
echo "👤 Setting up default admin user..."
cd backend
npm run create-admin
cd ..

# Start backend server
echo "🔧 Starting backend server..."
cd backend
npm run dev &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

# Start frontend server
echo "🎨 Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "✅ LabMonitor is starting up..."
echo "📱 Frontend: http://localhost:5173"
echo "🔌 Backend: http://localhost:4000"
echo "👤 Default admin: admin / admin123"
echo ""
echo "Press Ctrl+C to stop all servers"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping LabMonitor..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ LabMonitor stopped"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Wait for background processes
wait 