#!/bin/bash

echo "🚀 LabMonitor Cloud Deployment Script"
echo "====================================="

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "❌ Git repository not found. Please initialize git first:"
    echo "   git init"
    echo "   git add ."
    echo "   git commit -m 'Initial commit'"
    exit 1
fi

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "📦 Installing Railway CLI..."
    npm install -g @railway/cli
fi

echo "🔧 Setting up Railway deployment..."

# Login to Railway
echo "Please login to Railway..."
railway login

# Initialize Railway project
echo "Creating Railway project..."
railway init

# Set environment variables
echo "Setting environment variables..."
railway variables set PORT=4000
railway variables set JWT_SECRET=labmonitor_super_secret_key_2024_change_this_in_production

echo "📋 Next steps:"
echo "1. Add MongoDB database in Railway dashboard"
echo "2. Copy the MongoDB URI and set it as MONGODB_URI variable"
echo "3. Deploy your project: railway up"
echo "4. Get your backend URL from Railway dashboard"
echo "5. Update agent config with the new URL"

echo "✅ Setup complete! Follow the steps above to finish deployment." 