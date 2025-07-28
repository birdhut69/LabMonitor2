# LabMonitor - College Lab Management System

A comprehensive web-based system for monitoring and managing Windows-based PCs in computer labs from a centralized location.

## 🚀 Features

### Real-Time Monitoring
- **Live Dashboard**: Real-time grid view of all lab PCs with status indicators
- **System Metrics**: CPU usage, memory usage, and running processes
- **Visual Indicators**: Color-coded status (green for online, red for offline)
- **Auto-refresh**: Updates every 30 seconds automatically

### Process Management
- **Kill Processes**: Terminate specific applications instantly
- **Block Processes**: Prevent applications from running (with auto-kill)
- **Bulk Actions**: Kill or block processes across multiple devices
- **Individual Controls**: Per-device process management

### Security & Control
- **Screen Locking**: Lock individual or all screens remotely
- **System Shutdown**: Shutdown devices remotely
- **Message Broadcasting**: Send messages to users
- **Website Blocking**: Block specific websites
- **USB Device Control**: Block USB devices

### Exam Mode
- **One-Click Toggle**: Enable/disable exam mode across all devices
- **Comprehensive Restrictions**: 
  - Block internet access
  - Block USB devices
  - Disable task manager
  - Prevent screenshots
  - Disable right-click context menu
  - Block Alt+Tab switching
  - Prevent user logout

### Advanced Features
- **Screen Sharing**: Share one device's screen to others
- **Network Monitoring**: Monitor network usage and connections
- **Activity Logging**: Comprehensive audit trail
- **Device Grouping**: Organize devices by lab/group
- **Export Reports**: Generate CSV reports of devices and logs
- **Quick Actions**: Predefined actions for common tasks

### User Management
- **Role-based Access**: Admin and Lab Assistant roles
- **Secure Authentication**: JWT-based login system
- **User-friendly Interface**: Modern, responsive design

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Agent (PC)    │
│   (React.js)    │◄──►│   (Node.js)     │◄──►│   (Python)      │
│                 │    │                 │    │                 │
│ - Dashboard     │    │ - REST API      │    │ - System Monitor│
│ - Real-time UI  │    │ - WebSocket     │    │ - Command Exec  │
│ - User Auth     │    │ - MongoDB       │    │ - Security Ctrl │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.7 or higher)
- **MongoDB** (v4.4 or higher)
- **npm** or **yarn**

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd LabMonitor
```

### 2. Backend Setup
```bash
cd backend
npm install
npm start
```

The backend will run on `http://localhost:4000`

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

The frontend will run on `http://localhost:5173`

### 4. Agent Setup (on each PC)
```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure the agent
cp lab_agent_config.json.example lab_agent_config.json
# Edit lab_agent_config.json with your backend URL

# Run the agent
python lab_agent_updated.py
```

## ⚙️ Configuration

### Backend Configuration
Create a `.env` file in the backend directory:
```env
MONGODB_URI=mongodb://localhost:27017/labmonitor
JWT_SECRET=your-secret-key
PORT=4000
```

### Agent Configuration
Edit `lab_agent_config.json`:
```json
{
  "BACKEND_URL": "http://localhost:4000/api",
  "LAB_NAME": "Computer Lab A",
  "REPORT_INTERVAL": 30,
  "COMMAND_POLL_INTERVAL": 5
}
```

## 🔧 Usage

### Dashboard
1. **Login**: Use admin credentials (default: admin/admin)
2. **Monitor**: View all connected devices in real-time
3. **Control**: Use quick actions or individual device controls

### Exam Mode
1. **Enable**: Toggle exam mode switch in dashboard
2. **Monitor**: Watch for violations in real-time
3. **Disable**: Toggle off to restore normal operation

### Process Management
1. **View**: Click on any device to see running processes
2. **Kill**: Use kill button next to any process
3. **Block**: Block processes to prevent them from running

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Role-based Access**: Different permissions for different roles
- **Input Validation**: All inputs are validated and sanitized
- **HTTPS Support**: Ready for production deployment
- **Admin Privileges**: Agent requires admin rights for full functionality

## 🌐 Deployment

### Local Network Deployment
1. **Backend**: Run on a central server
2. **Frontend**: Access via web browser
3. **Agents**: Install on each lab PC

### Cloud Deployment
The system is ready for deployment on:
- **Railway**
- **Render**
- **Heroku**
- **Vercel**

## 📊 API Endpoints

### Devices
- `GET /api/devices` - Get all devices
- `POST /api/devices` - Register new device
- `PUT /api/devices/:id` - Update device status
- `DELETE /api/devices/:id` - Remove device

### Commands
- `GET /api/devices/:id/commands` - Get pending commands
- `POST /api/devices/:id/commands` - Send command
- `POST /api/devices/:id/commands/:cmdId/complete` - Mark command complete

### Exam Mode
- `POST /api/exam/toggle` - Toggle exam mode
- `GET /api/exam/status` - Get exam mode status

### Authentication
- `POST /api/register` - Register user
- `POST /api/login` - Login user

## 🛠️ Development

### Project Structure
```
LabMonitor/
├── backend/                 # Node.js backend
│   ├── models/             # MongoDB schemas
│   ├── routes/             # API routes
│   └── index.js            # Server entry point
├── frontend/               # React frontend
│   ├── src/
│   │   ├── pages/          # React components
│   │   └── App.jsx         # Main app
│   └── package.json
├── lab_agent_updated.py    # Python agent
├── requirements.txt        # Python dependencies
└── README.md
```

### Adding Features
1. **Backend**: Add routes in `backend/routes/`
2. **Frontend**: Add components in `frontend/src/pages/`
3. **Agent**: Add functions in `lab_agent_updated.py`

## 🐛 Troubleshooting

### Common Issues

**Agent not connecting:**
- Check backend URL in config
- Ensure backend is running
- Check network connectivity

**Commands not executing:**
- Verify agent has admin privileges
- Check command syntax
- Review agent logs

**Frontend not loading:**
- Check if backend is running
- Verify proxy configuration
- Check browser console for errors

### Logs
- **Backend**: Check console output
- **Frontend**: Check browser console
- **Agent**: Check terminal output

## 📈 Performance

- **Real-time Updates**: 30-second intervals
- **Command Polling**: 5-second intervals
- **Process Monitoring**: Continuous background monitoring
- **Scalability**: Designed for 50+ devices

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the troubleshooting section
- Review the logs
- Create an issue on GitHub

---

**LabMonitor** - Making lab management simple and efficient! 🎓 