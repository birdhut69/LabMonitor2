# LabMonitor Project Structure

## 📁 Clean Project Organization

```
MONITORInG/
├── 📁 agent/                          # 🆕 All agent-related files
│   ├── 🔧 lab_agent.py                # Main agent with DHCP auto-discovery
│   ├── 🔧 lab_agent_protected.py      # Protected version
│   ├── 📋 lab_agent_config.json       # Agent configuration
│   ├── 📋 lab_agent_offline_data.json # Offline data storage
│   ├── 📋 lab_deployment_config.json  # Deployment configuration
│   ├── 🧪 test_auto_discovery.py      # DHCP auto-discovery test
│   ├── 🧪 test_command.py             # Command testing
│   ├── 🧪 test_message.py             # Message testing
│   ├── 🚀 deploy_dhcp_agent.py        # DHCP deployment script
│   ├── 🚀 mass_deploy.py              # Mass deployment
│   ├── 🚀 install_agent.bat           # Windows installation
│   ├── 🚀 install_agent.ps1           # PowerShell installation
│   ├── 🚀 install_agent.sh            # Linux/macOS installation
│   ├── 📚 DHCP_AUTO_DISCOVERY.md      # Auto-discovery documentation
│   ├── 📚 DEPLOYMENT_GUIDE.md         # Deployment guide
│   ├── 📚 AGENT_DEPLOYMENT_SUMMARY.md # Deployment summary
│   └── 📚 README.md                   # Agent documentation
│
├── 📁 backend/                        # Node.js backend server
│   ├── 📁 models/                     # MongoDB schemas
│   ├── 📁 routes/                     # API endpoints
│   ├── 📁 scripts/                    # Utility scripts
│   ├── 📁 screenshots/                # Captured screenshots
│   ├── 🔧 index.js                    # Main server file
│   ├── 🔧 websocket-server.js         # WebSocket server
│   ├── 📋 config.js                   # Backend configuration
│   ├── 📋 package.json                # Backend dependencies
│   └── 📋 Procfile                    # Production deployment
│
├── 📁 frontend/                       # React frontend application
│   ├── 📁 src/                        # Source code
│   │   ├── 📁 components/             # React components
│   │   ├── 📁 pages/                  # Page components
│   │   ├── 📁 hooks/                  # Custom hooks
│   │   ├── 📁 context/                # React context
│   │   └── 📁 services/               # API services
│   ├── 📁 public/                     # Static assets
│   ├── 🔧 package.json                # Frontend dependencies
│   └── 🔧 vite.config.js              # Build configuration
│
├── 📁 logs/                           # Application logs
├── 📁 screens/                        # Screenshot storage
├── 📁 venv/                           # Python virtual environment
├── 📁 node_modules/                   # Node.js dependencies
│
├── 📋 README.md                       # Main project documentation
├── 📋 PROJECT_STRUCTURE.md            # This file
├── 📋 requirements.txt                # Python dependencies
├── 📋 package.json                    # Root package.json
├── 📋 railway.toml                    # Railway deployment config
├── 📋 deploy.sh                       # Deployment script
├── 📋 .gitignore                      # Git ignore rules
│
└── 📚 Documentation Files
    ├── 📋 CLEANUP_COMPLETE.md         # Cleanup documentation
    ├── 📋 FEATURE_TEST_RESULTS.md     # Feature test results
    ├── 📋 FINAL_VERIFICATION.md       # System verification
    ├── 📋 LabMonitor_Presentation.md  # Project presentation
    ├── 📋 MESSAGE_TROUBLESHOOTING.md  # Troubleshooting guide
    ├── 📋 PROJECT_STRUCTURE.md        # This file
    ├── 📋 RESTART_TROUBLESHOOTING.md  # Restart troubleshooting
    └── 📋 test_all_features.py        # Comprehensive testing
```

## 🎯 Key Improvements

### ✅ **Organized Agent Directory**
- **All agent files** are now in the `agent/` directory
- **Clear separation** between agent and server components
- **Comprehensive documentation** for agent deployment
- **Platform-specific scripts** for easy installation

### ✅ **Clean Root Directory**
- **Removed clutter** from root directory
- **Organized documentation** files
- **Clear project structure** for easy navigation
- **Maintained core files** in appropriate locations

### ✅ **Enhanced Documentation**
- **Agent-specific README** with detailed instructions
- **DHCP auto-discovery** documentation
- **Deployment guides** for all platforms
- **Troubleshooting guides** for common issues

## 🚀 Quick Access

### **Agent Operations**
```bash
cd agent/
python3 lab_agent.py                    # Run agent
python3 test_auto_discovery.py          # Test auto-discovery
python3 deploy_dhcp_agent.py            # Deploy agent
```

### **Backend Operations**
```bash
cd backend/
npm install                             # Install dependencies
npm start                               # Start server
```

### **Frontend Operations**
```bash
cd frontend/
npm install                             # Install dependencies
npm run dev                             # Start development server
```

## 📊 File Categories

### 🔧 **Core Application Files**
- `backend/` - Server application
- `frontend/` - Web interface
- `agent/` - Monitoring agents

### 🧪 **Testing & Development**
- `agent/test_*.py` - Agent tests
- `test_all_features.py` - System tests
- `venv/` - Python environment

### 📚 **Documentation**
- `README.md` - Main documentation
- `agent/README.md` - Agent documentation
- `*.md` - Various guides and troubleshooting

### 🚀 **Deployment**
- `agent/deploy_*.py` - Agent deployment
- `agent/install_*.sh/bat/ps1` - Platform installers
- `deploy.sh` - Main deployment script
- `railway.toml` - Cloud deployment

### 📋 **Configuration**
- `agent/*.json` - Agent configurations
- `backend/config.js` - Server configuration
- `package.json` - Dependencies
- `requirements.txt` - Python dependencies

## 🎉 Benefits of New Structure

1. **Easy Navigation** - Clear directory structure
2. **Quick Deployment** - All agent files in one place
3. **Better Documentation** - Organized guides and instructions
4. **Clean Maintenance** - Separated concerns and responsibilities
5. **Scalable Organization** - Easy to add new components

---

**Last Updated**: 2025-01-04  
**Structure Version**: 2.0.0 