# VS Code Tunnel/Port Forwarding Fix

## Problem
When accessing the app via VS Code port forwarding, the browser shows `localhost:3000` in the URL bar even though you're actually accessing via a tunnel. This causes the app to try connecting to `localhost:5000` which doesn't exist in the browser's context.

## Solution Options

### Option 1: Use External Browser (RECOMMENDED)
Instead of VS Code's Simple Browser, use your actual web browser:

1. In VS Code, open the PORTS panel
2. Find port 3000, right-click → **"Open in Browser"**
3. This will open in your system browser with the real tunnel URL (like `https://xxx-3000.app.github.dev`)
4. The app will auto-detect and work correctly

### Option 2: Manual URL Configuration
If auto-detection fails, manually set the backend URL:

1. Find your port 5000 forwarded address in VS Code PORTS panel
2. Copy that URL (e.g., `https://xyz-5000.app.github.dev`)
3. Edit `frontend/.env`:
   ```
   REACT_APP_API_URL=https://your-actual-5000-url.app.github.dev
   ```
4. Restart frontend: `cd frontend && npm start`

### Option 3: Use Port Proxy (If Above Don't Work)
Configure the React dev server to proxy API requests:

Edit `frontend/package.json`, add/modify:
```json
{
  "proxy": {
    "/api": {
      "target": "http://localhost:5000",
      "changeOrigin": true
    }
  }
}
```

Then in `frontend/src/services/api.js`, change:
```javascript
const API_BASE_URL = '/api';  // Use proxy, not direct URL
```

This way the frontend uses relative URLs and the dev server forwards them to port 5000.

## Quick Test

Open your browser's console (F12) and run:
```javascript
console.log('Origin:', window.location.origin);
console.log('Href:', window.location.href);
```

If you see `localhost`, you're using VS Code Simple Browser - switch to external browser.
If you see a `.app.github.dev` or similar URL, the auto-detection should work.

## Verifying It Works

1. Open the actual browser (not VS Code Simple Browser)
2. Go to your port 3000 forwarded URL
3. Open browser console (F12)
4. You should see: `API Backend URL: https://xxx-5000.app.github.dev`
5. Try uploading a PDF - it should work!

## Current Status

Backend is running and tested - uploads work perfectly when called directly.
The only issue is the frontend needs to know the correct backend URL when using VS Code tunneling.
