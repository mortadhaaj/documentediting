# VS Code Port Forwarding Setup

When using VS Code with port forwarding (tunneling), you need to forward BOTH ports and configure the frontend to use the backend's forwarded URL.

## Step-by-Step Instructions:

### 1. Forward Port 5000 (Backend)

In VS Code:
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type "Forward a Port" and select it
3. Enter `5000`
4. Set visibility to "Public" (important!)

You should now see port 5000 in the "Ports" panel.

### 2. Get Your Backend URL

In the VS Code "Ports" panel:
- Find port 5000
- Copy the "Forwarded Address" (it will look like: `https://xxxxx-5000.preview.app.github.dev`)

### 3. Update Frontend Configuration

Edit `frontend/.env.development`:

```bash
REACT_APP_API_URL=https://your-actual-forwarded-5000-url.preview.app.github.dev
```

Replace with your actual port 5000 forwarded URL.

### 4. Restart Frontend

```bash
cd frontend
npm start
```

The frontend will now use the tunneled backend URL.

## Verification

1. Open your browser to the port 3000 forwarded URL
2. Open Developer Tools (F12) → Console
3. Try uploading a PDF
4. You should see: "Uploading to: https://xxxxx-5000.preview.app.github.dev/api/upload"

## Quick Setup Script

Run this after forwarding port 5000:

```bash
# Get your port 5000 URL from VS Code Ports panel
BACKEND_URL="https://your-5000-url.preview.app.github.dev"

# Update .env file
echo "REACT_APP_API_URL=$BACKEND_URL" > frontend/.env.development

# Restart frontend
cd frontend
npm start
```

## Troubleshooting

**Issue: Still getting CORS errors**
- Make sure port 5000 visibility is set to "Public" in VS Code
- The backend has been configured with `origins: "*"` to allow all origins

**Issue: "Cannot reach server"**
- Verify port 5000 is forwarded in VS Code
- Check that the backend URL in `.env.development` is correct
- Make sure the backend is running: `curl http://localhost:5000/api/health`

**Issue: 404 errors**
- Make sure to include the full URL with protocol: `https://...`
- Don't include trailing slash

## Alternative: Use VS Code's Automatic Proxy

VS Code can automatically proxy requests. Update `frontend/package.json`:

```json
"proxy": {
  "/api": {
    "target": "http://localhost:5000",
    "changeOrigin": true
  }
}
```

Then in `frontend/src/services/api.js`, use relative URLs:
```javascript
const API_BASE_URL = '/api';  // Use proxy instead of direct URL
```
