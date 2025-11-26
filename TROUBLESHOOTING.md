# Troubleshooting Guide

## Issue 1: "register is not defined" Error

**Cause**: Static files (CSS/JS) not loading correctly

**Solution**: ✅ FIXED - Updated all file paths to use absolute paths

## Issue 2: Port 5000 Already in Use

**Error Message:**
```
Address already in use
Port 5000 is in use by another program
```

**Solution:**
```bash
# Kill the process using port 5000
lsof -ti:5000 | xargs kill -9

# Then restart
cd /home/manith/Documents/oceanai_project
./start.sh
```

## Issue 3: 404 Errors on Static Files

**Error in browser console:**
```
GET http://localhost:8000/static/css/style.css 404 (File not found)
GET http://localhost:8000/static/js/api.js 404 (File not found)
```

**Solution**: ✅ FIXED - Server now runs from `frontend/` directory

**Correct URL**: http://localhost:8000/templates/login.html

## Issue 4: Backend Won't Start

**Check if you have Gemini API key:**
```bash
cd backend
cat .env | grep GEMINI_API_KEY
```

If it shows `your-gemini-api-key-here`, you need to add your real key:

1. Get key from: https://makersuite.google.com/app/apikey
2. Edit `.env` file:
   ```bash
   nano backend/.env
   ```
3. Replace `your-gemini-api-key-here` with your actual key
4. Save and restart

## Issue 5: Module Not Found Errors

**Error:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

## Issue 6: Cannot Connect to Backend

**Check if backend is running:**
```bash
curl http://localhost:5000/api/auth/login -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test"}'
```

**Expected response:**
```json
{"error": "Invalid credentials"}
```

If you get "Connection refused", backend is not running.

**Start backend manually:**
```bash
cd backend
source venv/bin/activate
python app.py
```

## Issue 7: Frontend Not Loading

**Check if frontend server is running:**
```bash
curl http://localhost:8000/templates/login.html
```

If it fails, start frontend manually:
```bash
cd frontend
python3 -m http.server 8000
```

## Quick Reset

If everything is broken, do a complete reset:

```bash
# Stop all servers
lsof -ti:5000 | xargs kill -9
lsof -ti:8000 | xargs kill -9

# Reset database
cd backend
rm database.db
python database.py

# Reinstall dependencies
source venv/bin/activate
pip install -r requirements.txt

# Start everything
cd ..
./start.sh
```

## Testing Checklist

Before using the app:

- [ ] Gemini API key added to `backend/.env`
- [ ] Backend running on port 5000
- [ ] Frontend running on port 8000
- [ ] Can access http://localhost:8000/templates/login.html
- [ ] No errors in browser console (F12)
- [ ] Static files loading correctly (CSS shows styling)

## Common Issues Fixed

✅ **Static file paths** - Changed from `../static/` to `/static/`  
✅ **Navigation URLs** - Changed from `login.html` to `/templates/login.html`  
✅ **Server directory** - Frontend now runs from `frontend/` not `frontend/templates/`  
✅ **CORS issues** - Flask-CORS properly configured  

## Still Having Issues?

1. Check this file first
2. Check `SETUP_GUIDE.md` for detailed setup
3. Check browser console (F12) for JavaScript errors
4. Check terminal output for backend errors
5. Verify Gemini API key is valid

## Need to Test Backend API Directly?

Use curl to test endpoints:

```bash
# Test registration
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"password123"}'

# Test login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"password123"}'
```

## Browser Console Errors

Open DevTools (F12) and check Console tab:

- **"register is not defined"** → JS file not loading (check Network tab)
- **"CORS error"** → Backend not running or CORS issue
- **"401 Unauthorized"** → Token expired or invalid
- **"Failed to fetch"** → Backend not running on port 5000

## Final Check

Everything working if:
1. Backend console shows: `Running on http://127.0.0.1:5000`
2. Frontend console shows: `Serving HTTP on 0.0.0.0 port 8000`
3. Browser shows styled login page (not plain HTML)
4. No errors in browser console
5. Can click "Register here" and see register page

✅ If all above are true, the app is working correctly!
