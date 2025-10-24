# 🔐 Consent PIN Feature - Your UPI-like Security Code

## What is the Consent PIN?

A Consent PIN is like a UPI PIN for your health records. When a doctor or hospital requests access to your medical records, you'll use this 4-digit PIN to approve the request - no OTP hassle!

---

## How It Works:

### Step 1: Create Account
1. Go to `http://localhost:8080/files/patient_auth.html`
2. Enter:
   - **Aadhaar/ABHA ID** (e.g., `123456789012`)
   - **Full Name** (e.g., `Aryan Kumar`)
   - **Mobile Number** (e.g., `9876543210`)
3. Click **"Access Dashboard"**

### Step 2: Set Consent PIN (NEW!)
After account creation, you'll see a new form:
- **Enter 4-digit Consent PIN** (e.g., `1234`)
- **Confirm PIN** (enter same PIN again)
- Click **"Set Consent PIN"**

### Step 3: Dashboard Access
- PIN is stored securely in your account
- You'll be redirected to your dashboard
- Your Consent PIN is now active!

---

## Features:

✅ **4-digit PIN** - Easy to remember, like UPI  
✅ **One-time setup** - Set it once during registration  
✅ **Secure** - Stored in database (should be hashed in production)  
✅ **No OTP needed** - Quick consent approval  
✅ **Future-ready** - Can be used for doctor consent requests

---

## Flow Diagram:

```
Enter Aadhaar + Name + Mobile
         ↓
   Click "Access Dashboard"
         ↓
   [New User?] → Yes → Set Consent PIN (4 digits)
         ↓                      ↓
         No                Confirm PIN
         ↓                      ↓
    Dashboard  ← ─ ─ ─ ─  PIN Saved!
```

---

## Database Schema:

```sql
Patient Table:
- patient_id: Aadhaar/ABHA ID (PRIMARY KEY)
- name: Full name
- contact: Mobile number
- consent_pin: 4-digit PIN (e.g., "1234")
- doctor_id: Assigned doctor
```

---

## API Endpoints:

### 1. Direct Access (Create/Login)
```
POST /api/patient/direct-access
Body: {
  "aayushman_id": "123456789012",
  "name": "Aryan Kumar",
  "mobile": "9876543210"
}
Response: {
  "success": true,
  "is_new_user": true,  // If true, show PIN setup
  "patient_id": "123456789012",
  "name": "Aryan Kumar"
}
```

### 2. Set Consent PIN (New Users Only)
```
POST /api/patient/set-consent-pin
Body: {
  "patient_id": "123456789012",
  "consent_pin": "1234"
}
Response: {
  "success": true,
  "message": "Consent PIN set successfully"
}
```

---

## Security Notes:

⚠️ **Current Implementation (Development):**
- PIN stored as plain text in database
- No encryption

🔒 **For Production:**
- Hash PIN using bcrypt or similar
- Add rate limiting (max 3 attempts)
- Add PIN recovery mechanism
- Implement PIN expiry/rotation
- Add 2FA for PIN reset

---

## Usage Example:

### New User Flow:
1. Enter Aadhaar: `123456789012`
2. Enter Name: `Aryan Kumar`
3. Enter Mobile: `9876543210`
4. Click "Access Dashboard"
5. **[NEW SCREEN]** Set PIN: `1234`
6. Confirm PIN: `1234`
7. Click "Set Consent PIN"
8. ✅ Redirected to dashboard

### Existing User Flow:
1. Enter Aadhaar: `123456789012`
2. Enter Name: `Aryan Kumar`
3. Enter Mobile: `9876543210`
4. Click "Access Dashboard"
5. ✅ Directly to dashboard (PIN already set)

---

## Future Enhancements:

📋 **Doctor Consent Request:**
- Doctor requests access to patient records
- Patient receives notification
- Patient enters Consent PIN to approve
- Doctor gets access for specified duration

🔔 **Consent Management:**
- View all consent requests
- Approve/Deny with PIN
- Revoke access anytime
- View consent history

---

## Testing:

1. **Start servers:**
   ```powershell
   # Backend
   cd backend
   python app.py
   
   # Frontend (new terminal)
   cd C:\Users\aryan\Desktop\Startup
   python -m http.server 8080
   ```

2. **Open browser:**
   `http://localhost:8080/files/patient_auth.html`

3. **Test new user:**
   - Aadhaar: `123456789012`
   - Name: `Test User`
   - Mobile: `9999999999`
   - PIN: `1234`
   - ✅ Should show PIN setup screen

4. **Test existing user:**
   - Enter same Aadhaar again
   - ✅ Should skip PIN setup

---

**Your consent PIN system is now active!** 🎉

Just like UPI makes payments easy, your Consent PIN makes health record access secure and convenient.
