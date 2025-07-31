# 🖥️ LabMonitor - Advanced Laboratory Management System

A professional-grade laboratory monitoring and management system designed for educational institutions. LabMonitor provides real-time device monitoring, exam mode functionality, and comprehensive administrative controls.

![LabMonitor Dashboard](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Version](https://img.shields.io/badge/Version-2.0.0-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

### 🔐 **Authentication & Security**
- **JWT-based Authentication** with secure token management
- **Role-based Access Control** (Admin & Assistant roles)
- **Password Security** with bcrypt hashing
- **Session Management** with automatic token refresh
- **Security Headers** with Helmet.js protection

### 📊 **Real-time Monitoring**
- **Live Device Status** with real-time updates
- **System Metrics** (CPU, Memory, Disk usage)
- **Process Monitoring** with kill/block capabilities
- **Network Monitoring** with connection tracking
- **Activity Logging** with comprehensive audit trails

### 🎓 **Exam Mode**
- **Internet Blocking** across all devices
- **USB Device Control** with automatic blocking
- **Application Restrictions** with process blocking
- **System Lockdown** with Task Manager disabling
- **Screen Capture Prevention** with screenshot blocking

### 🖥️ **Device Management**
- **Multi-Platform Support** (Windows, macOS, Linux)
- **Bulk Operations** for efficient management
- **Remote Commands** with instant execution
- **Screen Viewing** with real-time streaming
- **Message Broadcasting** to all devices

### 📈 **Analytics & Reporting**
- **System Overview** with key metrics
- **Device Statistics** with performance tracking
- **Activity Reports** with detailed logging
- **Export Functionality** (PDF, Excel)
- **Historical Data** with trend analysis

### 🎨 **Modern UI/UX**
- **Responsive Design** for all screen sizes
- **Dark/Light Theme** with automatic switching
- **Material-UI Components** for consistency
- **Real-time Updates** with WebSocket integration
- **Professional Branding** with modern aesthetics

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v16 or higher)
- **MongoDB** (v4.4 or higher)
- **Python** (v3.8 or higher) - for agent scripts

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/labmonitor.git
   cd labmonitor
   ```

2. **Install dependencies**
   ```bash
   # Backend dependencies
   cd backend
   npm install
   
   # Frontend dependencies
   cd ../frontend
   npm install
   ```

3. **Set up environment variables**
   ```bash
   # Create .env file in backend directory
   cp backend/.env.example backend/.env
   
   # Edit the .env file with your configuration
   MONGODB_URI=mongodb://localhost:27017/labmonitor
   JWT_SECRET=your-secret-key-here
   PORT=4000
   ```

4. **Set up default users**
   ```bash
   cd backend
   node scripts/setupDefaultUsers.js
   ```

5. **Start the servers**
   ```bash
   # Start backend (Terminal 1)
   cd backend
   npm start
   
   # Start frontend (Terminal 2)
   cd frontend
   npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:4000
   - Health Check: http://localhost:4000/api/health

## 🔑 Default Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Administrator |
| assistant | assistant123 | Lab Assistant |
| demo | demo123 | Assistant |

⚠️ **Important**: Change these passwords in production!

## 📱 Usage Guide

### Dashboard Overview
The main dashboard provides:
- **System Statistics** with real-time metrics
- **Device Grid** with status indicators
- **Quick Actions** for bulk operations
- **Exam Mode Toggle** for security activation
- **Real-time Notifications** for system events

### Device Management
1. **View Devices**: See all connected devices with status
2. **Filter & Search**: Use filters to find specific devices
3. **Individual Actions**: Click devices for detailed controls
4. **Bulk Operations**: Select multiple devices for batch actions
5. **Screen Viewing**: Real-time screen monitoring capability

### Exam Mode
1. **Activate Exam Mode**: Toggle exam mode for all devices
2. **Configure Settings**: Set specific restrictions
3. **Monitor Compliance**: Track device compliance
4. **Deactivate**: Return to normal operation

### User Management
- **Role-based Access**: Different permissions for different roles
- **Session Management**: Secure login/logout functionality
- **Profile Management**: User profile and settings

## 🛠️ Development

### Project Structure
```
labmonitor/
├── frontend/                 # React frontend application
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/          # Page components
│   │   ├── hooks/          # Custom React hooks
│   │   ├── context/        # React context providers
│   │   └── services/       # API service functions
│   └── public/             # Static assets
├── backend/                 # Node.js backend server
│   ├── routes/             # API route handlers
│   ├── models/             # MongoDB schemas
│   ├── scripts/            # Utility scripts
│   └── websocket-server.js # WebSocket server
├── lab_agent_updated.py    # Python agent for devices
└── docs/                   # Documentation
```

### API Endpoints

#### Authentication
- `POST /api/auth/login` - User login
- `GET /api/auth/verify` - Token verification
- `POST /api/auth/logout` - User logout
- `GET /api/auth/profile` - User profile

#### Devices
- `GET /api/devices` - Get all devices
- `POST /api/devices/:id/command` - Send command to device
- `PUT /api/devices/:id` - Update device settings

#### Settings
- `GET /api/settings` - Get system settings
- `PUT /api/settings` - Update system settings

#### Exam Mode
- `POST /api/exam/toggle` - Toggle exam mode
- `GET /api/exam/status` - Get exam mode status

### WebSocket Events
- `device_status` - Real-time device status updates
- `screen_data` - Screen viewing data
- `command_response` - Command execution responses

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
MONGODB_URI=mongodb://localhost:27017/labmonitor
JWT_SECRET=your-secret-key-here
PORT=4000
NODE_ENV=development
```

#### Agent Configuration
Edit `lab_agent_updated.py` to configure:
- Backend URL
- Device identification
- Update intervals
- Security settings

### System Settings
Access system settings through the admin panel:
- **Security Settings**: Password policies, session timeouts
- **Notification Settings**: Email and webhook configurations
- **Network Settings**: IP whitelisting and firewall rules
- **Agent Settings**: Update intervals and retry policies

## 🚀 Deployment

### Production Deployment

1. **Build the frontend**
   ```bash
   cd frontend
   npm run build
   ```

2. **Set production environment**
   ```bash
   export NODE_ENV=production
   ```

3. **Start the production server**
   ```bash
   cd backend
   npm start
   ```

### Docker Deployment
```bash
# Build and run with Docker
docker-compose up -d
```

### Agent Deployment
```bash
# Deploy agent to lab devices
python lab_agent_updated.py
```

## 🔒 Security Features

### Authentication Security
- **JWT Tokens** with expiration
- **Password Hashing** with bcrypt
- **Rate Limiting** to prevent brute force
- **Session Management** with secure storage

### Data Protection
- **Input Validation** on all endpoints
- **XSS Protection** with Content Security Policy
- **CORS Configuration** for cross-origin requests
- **SQL Injection Prevention** with parameterized queries

### Network Security
- **HTTPS Enforcement** in production
- **Security Headers** with Helmet.js
- **IP Whitelisting** for restricted access
- **Firewall Rules** for network protection

## 📊 Monitoring & Logging

### Application Monitoring
- **Health Checks** with detailed metrics
- **Performance Monitoring** with memory usage
- **Error Tracking** with comprehensive logging
- **Uptime Monitoring** with automatic alerts

### Audit Logging
- **User Actions** with timestamp tracking
- **System Events** with detailed logging
- **Security Events** with alert notifications
- **Data Changes** with version tracking

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit your changes** (`git commit -m 'Add amazing feature'`)
4. **Push to the branch** (`git push origin feature/amazing-feature`)
5. **Open a Pull Request**

### Development Guidelines
- Follow the existing code style
- Add tests for new features
- Update documentation for changes
- Ensure all tests pass before submitting

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- [API Documentation](docs/api.md)
- [User Guide](docs/user-guide.md)
- [Deployment Guide](docs/deployment.md)
- [Troubleshooting](docs/troubleshooting.md)

### Getting Help
- **Issues**: Create an issue on GitHub
- **Discussions**: Use GitHub Discussions
- **Email**: support@labmonitor.com

### Community
- **Discord**: Join our community server
- **Twitter**: Follow for updates
- **Blog**: Read our latest articles

## 🙏 Acknowledgments

- **Material-UI** for the component library
- **React** for the frontend framework
- **Node.js** for the backend runtime
- **MongoDB** for the database
- **WebSocket** for real-time communication

## 📈 Roadmap

### Version 2.1 (Q2 2024)
- [ ] Mobile app for iOS/Android
- [ ] Advanced analytics dashboard
- [ ] Machine learning for anomaly detection
- [ ] Multi-language support

### Version 2.2 (Q3 2024)
- [ ] Cloud deployment options
- [ ] Advanced reporting engine
- [ ] Integration with LMS systems
- [ ] API for third-party integrations

### Version 3.0 (Q4 2024)
- [ ] AI-powered monitoring
- [ ] Predictive maintenance
- [ ] Advanced security features
- [ ] Enterprise-grade scalability

---

**LabMonitor** - Empowering educational institutions with advanced laboratory management technology.

Made with ❤️ for the education community. 