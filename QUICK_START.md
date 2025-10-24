# 🚀 Quick Start Guide

## Step 1: Install Dependencies

Open PowerShell and run:

```powershell
cd C:\Users\aryan\Desktop\Startup\backend
pip install -r requirements.txt
```

## Step 2: Set Up Email for OTP

1. Go to https://myaccount.google.com/apppasswords
2. Generate an App Password for "Mail"
3. Open `backend/app.py`
4. Find line ~20 and update:
   ```python
   EMAIL_PASSWORD = 'paste-your-16-char-password-here'
   ```
5. Save the file

## Step 3: Start Backend

```powershell
cd C:\Users\aryan\Desktop\Startup\backend
python app.py
```

You should see:
```
* Running on http://127.0.0.1:5000
```

## Step 4: Open Frontend

### Option A: Using VS Code Live Server
1. Right-click on `files/patient_auth.html`
2. Select "Open with Live Server"

### Option B: Direct Browser
1. Open `files/patient_auth.html` in Chrome/Firefox
2. Make sure backend is running!

## Step 5: Test It!

### New User Signup:
1. Enter your email
2. Click "Send OTP"
3. Check your email for 6-digit code
4. Enter OTP and verify
5. Set your name and password
6. Done! You're logged in

### Existing User Login:
1. Enter email + password
2. Click "Login"
3. Done!

## 📄 Available Pages

- `files/auth.html` - Combined patient/doctor login (by ID)
- `files/patient_auth.html` - Patient email/OTP login ✨ **USE THIS**
- `files/doctor_auth.html` - Doctor username/password login

## 🔧 Troubleshooting

**Backend won't start?**
- Run: `cd C:\Users\aryan\Desktop\Startup\backend`
- Then: `python app.py`

**OTP not sending?**
- Check App Password is set in `backend/app.py`
- Verify 2-Step Verification is enabled on Gmail

**"Unable to connect to server"?**
- Make sure backend is running on http://localhost:5000
- Check Windows Firewall isn't blocking port 5000

## ✅ You're All Set!

Everything is fixed and ready to use. The authentication system now:
- ✅ Sends real OTPs via email
- ✅ Stores user passwords
- ✅ Has proper login/signup flow
- ✅ No duplicate code showing on pages

**Need help?** Check `AUTH_SYSTEM_FIXED.md` for detailed info!
