# 🔧 OTP Verification Troubleshooting Guide

## Problem: "Unable to connect to server" error during OTP verification

The OTP email is being sent successfully, but the verification step fails with "Unable to connect to server."

---

## 📋 Quick Diagnostic Steps

### Step 1: Open Browser Developer Tools
1. Open your browser (Chrome/Edge/Firefox)
2. Press `F12` to open Developer Tools
3. Go to the **Console** tab
4. Try to verify the OTP again
5. Look for any error messages in red

**What to look for:**
- `CORS error` - Cross-Origin Resource Sharing issue
- `Failed to fetch` - Network connection issue
- `404` or `500` errors - Backend endpoint issues
- Any other error messages

---

### Step 2: Test Backend Connection

1. **Make sure the backend server is running:**
   ```powershell
   cd backend
   python app.py
   ```
   You should see:
   ```
   * Running on http://127.0.0.1:5000
   * Running on http://localhost:5000
   ```

2. **Open the test page:**
   - Open `test-connection.html` in your browser
   - Click "Test Connection"
   - Click "Test Verify OTP"
   - Check the results

---

### Step 3: Check Network Tab

1. Open Developer Tools (`F12`)
2. Go to **Network** tab
3. Try to verify OTP again
4. Look for the request to `/api/patient/verify-otp`
5. Click on it to see:
   - **Status Code** (should be 200)
   - **Request Headers**
   - **Response**

---

## 🔍 Common Issues & Solutions

### Issue 1: CORS Error
**Symptoms:**
- Console shows: "Access to fetch... has been blocked by CORS policy"
- Network tab shows the request is "CORS error"

**Solution:**
✅ CORS is already configured in your backend (`app.py` line 13)
```python
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)
```

If still having issues:
1. Restart the backend server
2. Clear browser cache (`Ctrl+Shift+Delete`)
3. Try in incognito/private mode

---

### Issue 2: Backend Not Running
**Symptoms:**
- Console shows: "Failed to fetch"
- Test connection page shows "Connection Failed"
- Can't access http://localhost:5000

**Solution:**
1. Start the backend server:
   ```powershell
   cd backend
   python app.py
   ```
2. Check if port 5000 is already in use:
   ```powershell
   netstat -ano | findstr :5000
   ```
3. If port is in use, kill the process or change port in:
   - `backend/app.py` (last line: `app.run(..., port=5000)`)
   - `js/patient_auth.js` (line 1: `SERVER_URL`)

---

### Issue 3: Wrong Server URL
**Symptoms:**
- Works on backend test but not in browser
- Different error messages

**Solution:**
Check if the HTML file is opened correctly:
- ❌ Bad: `file:///C:/Users/.../patient_auth.html`
- ✅ Good: Use Live Server in VS Code or open via `http://`

To use Live Server:
1. Install "Live Server" extension in VS Code
2. Right-click `index.html` or `patient_auth.html`
3. Select "Open with Live Server"

---

### Issue 4: Email Variable Not Set
**Symptoms:**
- Console shows: "email: undefined" or "email: null"
- Backend logs show "Email and OTP are required"

**Solution:**
The `currentEmail` variable must be set when sending OTP. Check:
1. Did you click "Send OTP" first?
2. Check console logs for `currentEmail` value
3. Make sure email form was submitted before OTP form

**Debug code added to `patient_auth.js`:**
```javascript
console.log('Sending OTP verification request...', { email: currentEmail, otp });
```

---

### Issue 5: Firewall/Antivirus Blocking
**Symptoms:**
- Connection works sometimes but not always
- Random failures

**Solution:**
1. Temporarily disable firewall/antivirus
2. Add exception for Python/Flask
3. Allow localhost connections

---

## 🧪 Testing with Enhanced Logging

I've updated `patient_auth.js` with detailed console logging. Now when you:

1. **Send OTP:**
   ```
   Console shows:
   - "Sending OTP request for email: [email]"
   - "Send OTP response status: 200"
   - "Send OTP response data: {success: true, ...}"
   ```

2. **Verify OTP:**
   ```
   Console shows:
   - "Sending OTP verification request... {email: ..., otp: ...}"
   - "Response status: 200"
   - "Response ok: true"
   - "Response data: {success: true, ...}"
   ```

3. **If error occurs:**
   ```
   Console shows:
   - "Error verifying OTP: [detailed error message]"
   ```

---

## 📝 Step-by-Step Testing Procedure

### Test 1: Backend Server
```powershell
# Terminal 1: Start backend
cd backend
python app.py

# Should see:
# * Running on http://127.0.0.1:5000
# * Running on http://localhost:5000
```

### Test 2: Connection Test Page
1. Open `test-connection.html` in browser
2. Click all three test buttons:
   - ✅ Test Connection
   - ✅ Test Send OTP
   - ✅ Test Verify OTP
3. All should show green success or yellow warnings (not red errors)

### Test 3: Actual Flow
1. Open `files/patient_auth.html` (use Live Server if possible)
2. Open Developer Tools (`F12`) → Console tab
3. Enter email and click "Send OTP"
4. Watch console for logs
5. Check email for OTP
6. Enter OTP and click "Verify OTP"
7. Watch console for detailed logs
8. Check what error appears

---

## 🐛 Debugging Checklist

When you test OTP verification, check:

- [ ] Backend server is running (`python app.py`)
- [ ] No errors in backend terminal
- [ ] Browser console is open (F12)
- [ ] Network tab shows request to `/api/patient/verify-otp`
- [ ] Request status is 200 OK
- [ ] `currentEmail` variable is set (check console)
- [ ] OTP is 6 digits
- [ ] OTP hasn't expired (10 minutes)
- [ ] Not more than 3 failed attempts

---

## 📊 What to Report

If still having issues, provide:

1. **Backend terminal output:**
   - Copy any errors or logs

2. **Browser console logs:**
   - Copy all messages when verifying OTP

3. **Network tab info:**
   - Status code of `/api/patient/verify-otp` request
   - Response body

4. **Test results:**
   - Results from `test-connection.html`

---

## 🎯 Expected Flow

```
User enters email → Clicks "Send OTP"
    ↓
Frontend: fetch('/api/patient/send-otp')
    ↓
Backend: Generates OTP, sends email
    ↓
User receives OTP email
    ↓
User enters OTP → Clicks "Verify OTP"
    ↓
Frontend: fetch('/api/patient/verify-otp', {email, otp})
    ↓
Backend: Validates OTP, creates/finds patient
    ↓
Frontend: Shows password form (new user) OR redirects to dashboard (existing)
```

---

## ✅ Next Steps

1. **Start backend server**
2. **Open test-connection.html** and run all tests
3. **Open browser console** (F12)
4. **Try OTP verification** with logging enabled
5. **Check console for detailed error messages**
6. **Report findings** with console logs

The enhanced logging will show exactly where the issue is occurring!
