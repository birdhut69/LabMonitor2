# ngrok Setup for LabMonitor

## What is ngrok?
ngrok creates a secure tunnel to your local server, making it accessible from anywhere via a public URL.

## Setup Steps:

### 1. Install ngrok
```bash
# Download ngrok
curl -O https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-darwin-amd64.tgz
tar -xzf ngrok-v3-stable-darwin-amd64.tgz

# Move to PATH
sudo mv ngrok /usr/local/bin/
```

### 2. Create Free Account
1. Go to https://ngrok.com/
2. Sign up for free account
3. Get your authtoken
4. Run: `ngrok config add-authtoken YOUR_TOKEN`

### 3. Expose Your Server
```bash
# Start your backend server first
cd backend && npm start

# In another terminal, expose port 4000
ngrok http 4000
```

### 4. Update Agent Config
Use the ngrok URL:
```json
{
  "BACKEND_URL": "https://abc123.ngrok.io/api",
  "LAB_NAME": "Lab A",
  "REPORT_INTERVAL": 10
}
```

## Benefits:
- ✅ Instant public access
- ✅ No network configuration needed
- ✅ Free tier available
- ✅ HTTPS included

## Limitations:
- ❌ URL changes each time you restart ngrok
- ❌ Free tier has rate limits
- ❌ Not suitable for production 