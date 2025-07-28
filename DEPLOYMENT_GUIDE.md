# LabMonitor Cloud Deployment Guide

## 🚀 Deploy to Railway (Recommended)

### Step 1: Set Up Railway Account
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub (recommended) or email
3. Create a new project

### Step 2: Connect Your Repository
1. Click "Deploy from GitHub repo"
2. Select your LabMonitor repository
3. Railway will automatically detect it's a Node.js app

### Step 3: Set Environment Variables
In Railway dashboard, go to your project → Variables tab and add:

```
PORT=4000
JWT_SECRET=your_super_secret_jwt_key_here
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/labmonitor
```

### Step 4: Set Up MongoDB
1. In Railway dashboard, click "New" → "Database" → "MongoDB"
2. Railway will automatically add `MONGODB_URI` to your environment variables
3. Copy the MongoDB URI and update your environment variables

### Step 5: Deploy
1. Railway will automatically deploy when you push to GitHub
2. Or click "Deploy" in the Railway dashboard
3. Wait for deployment to complete

### Step 6: Get Your Backend URL
1. In Railway dashboard, go to your project
2. Click on your service
3. Copy the generated URL (e.g., `https://your-app-name.railway.app`)

### Step 7: Update Agent Configuration
On each agent device, update `lab_agent_config.json`:

```json
{
  "BACKEND_URL": "https://your-app-name.railway.app/api",
  "LAB_NAME": "Lab A",
  "REPORT_INTERVAL": 10
}
```

---

## 🔧 Alternative Cloud Platforms

### Render
1. Go to [render.com](https://render.com)
2. Connect GitHub repository
3. Create new Web Service
4. Set environment variables
5. Deploy

### Heroku
1. Go to [heroku.com](https://heroku.com)
2. Create new app
3. Connect GitHub repository
4. Add MongoDB add-on
5. Set environment variables
6. Deploy

### Vercel
1. Go to [vercel.com](https://vercel.com)
2. Import GitHub repository
3. Configure as Node.js app
4. Set environment variables
5. Deploy

---

## 📋 Environment Variables Required

```
PORT=4000
JWT_SECRET=your_secret_key_here
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/labmonitor
```

---

## 🎯 Benefits of Cloud Deployment

✅ **Always Accessible**: Your backend is available 24/7
✅ **No Network Issues**: No need to worry about local network connectivity
✅ **Scalable**: Can handle multiple labs and devices
✅ **Secure**: HTTPS encryption by default
✅ **Reliable**: 99.9% uptime guarantee

---

## 🔍 Testing Your Deployment

1. **Test Health Endpoint**:
   ```
   https://your-app-name.railway.app/api/health
   ```

2. **Test Devices Endpoint**:
   ```
   https://your-app-name.railway.app/api/devices
   ```

3. **Update Agent Config** and test connection

---

## 🆘 Troubleshooting

### Common Issues:
- **Environment Variables**: Make sure all required variables are set
- **MongoDB Connection**: Verify MongoDB URI is correct
- **Port Configuration**: Railway automatically sets PORT, don't override
- **CORS Issues**: Backend is configured to allow all origins

### Getting Help:
- Check Railway logs in dashboard
- Verify environment variables
- Test endpoints manually
- Check MongoDB connection

---

**Your LabMonitor backend will be accessible from anywhere in the world! 🌍** 