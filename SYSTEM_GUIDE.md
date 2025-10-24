# Healthcare Portal System Guide

## 🏥 System Overview

Your healthcare portal now has a complete authentication and access management system connecting patients and doctors.

---

## 🔐 Default Doctor Credentials

**Username:** `admin`  
**Password:** `admin123`  
**Doctor ID:** `1`  
**Name:** Dr. John Smith

> **Note:** This doctor is automatically created when the backend starts for the first time.

---

## 🚀 How to Start the System

### 1. Start the Backend Server
```powershell
cd backend
python app.py
```
The server will run on: `http://localhost:5000`

### 2. Open the Website
Open `index.html` in your browser or use Live Server in VS Code.

---

## 📱 User Flows

### For Patients:

1. **Landing Page** (`index.html`)
   - Click "Get Started" or "Patient Login" in the navbar
   
2. **Patient Login/Signup** (`files/patient_auth.html`)
   - **New Users (OTP Method):**
     - Enter your email
     - Click "Send OTP"
     - Check your email for the 6-digit OTP
     - Enter the OTP and click "Verify OTP"
     - Set your full name and password
     - Click "Complete Registration"
   
   - **Existing Users (Password Method):**
     - Enter your email and password
     - Click "Login"

3. **Give Doctor Access**
   - After logging in, navigate to the access management page
   - You'll see your Patient ID (e.g., `P20251015120936fb504d`)
   - Enter Doctor ID: `1` (for Dr. John Smith)
   - Click "Request Access"
   - ✅ Now Dr. John Smith can view and create medical records for you!

### For Doctors:

1. **Landing Page** (`index.html`)
   - Click "Doctor Login" in the navbar
   
2. **Doctor Login** (`files/doctor_auth.html`)
   - Username: `admin`
   - Password: `admin123`
   - Click "Login"

3. **Doctor Dashboard**
   - View all patients who have granted you access
   - See their medical records
   - Create new medical records for patients
   - Each record includes:
     - Diagnosis Type
     - Symptoms
     - Prescription
     - Follow-up instructions

---

## 🔗 System Architecture

### Navigation Flow:
```
index.html (Landing Page)
├── Patient Flow
│   ├── files/patient_auth.html (Login/Signup)
│   ├── files/patientdashboard.html (Dashboard)
│   ├── files/patient-access.html (Grant Doctor Access)
│   └── files/patientmedicalrecord.html (View Records)
│
└── Doctor Flow
    ├── files/doctor_auth.html (Login)
    ├── files/doctor-dashboard.html (Dashboard)
    └── files/doctorpatientrecords.html (Manage Records)
```

### Backend API Endpoints:
- `/api/patient/send-otp` - Send OTP to email
- `/api/patient/verify-otp` - Verify OTP
- `/api/patient/set-password` - Set password for new users
- `/api/patient/login` - Login with email/password
- `/api/doctor/login` - Doctor login
- `/api/request-access` - Patient grants doctor access
- `/api/get-requests/{doctor_id}` - Get patients for a doctor
- `/api/create-record` - Create medical record
- `/api/get-records/{patient_id}` - Get patient records

---

## 🎯 Key Features

### Patient Features:
✅ OTP-based signup (email verification)  
✅ Password-based login  
✅ Generate unique Patient ID  
✅ Grant access to doctors by Doctor ID  
✅ View medical records  
✅ Secure authentication  

### Doctor Features:
✅ Username/password login  
✅ View all patients with granted access  
✅ Create medical records  
✅ View patient history  
✅ Manage diagnoses, prescriptions, and follow-ups  

---

## 🔧 Configuration

### Email Setup (for OTP):
Edit `backend/app.py`:
```python
EMAIL_ADDRESS = 'your-email@gmail.com'
EMAIL_PASSWORD = 'your-app-password'  # Gmail App Password
```

See `EMAIL_SETUP.md` for detailed instructions on setting up Gmail App Password.

---

## 📊 Database Structure

### Tables:
1. **Doctor** - Stores doctor credentials
2. **Patient** - Stores patient information and login credentials
3. **MedicalRecord** - Links patients, doctors, and medical data

### Relationships:
- One Doctor can have many Patients
- One Patient can have many MedicalRecords
- Each MedicalRecord belongs to one Patient and one Doctor

---

## 🐛 Troubleshooting

### OTP Not Received:
1. Check if the backend server is running
2. Verify Gmail App Password is correct
3. Check spam/junk folder
4. Ensure internet connectivity
5. See `EMAIL_SETUP.md` for Gmail configuration

### Doctor Can't See Patient:
1. Ensure patient has granted access using Doctor ID `1`
2. Check if backend is running
3. Verify patient used the correct Doctor ID

### Login Issues:
- **Patient:** Check if you completed registration with OTP
- **Doctor:** Use username `admin` and password `admin123`
- Clear browser cache if needed

---

## 🔐 Security Notes

⚠️ **For Development Only:**
- Passwords are stored in plain text (use hashing in production)
- Default doctor credentials are hardcoded (change in production)
- CORS is open to all origins (restrict in production)

🔒 **For Production, implement:**
- Password hashing (bcrypt)
- JWT tokens for authentication
- HTTPS/SSL encryption
- Environment variables for secrets
- Rate limiting for OTP requests

---

## 📝 Quick Reference

| Action | Page | Credentials |
|--------|------|-------------|
| Patient Signup | `files/patient_auth.html` | Email + OTP |
| Patient Login | `files/patient_auth.html` | Email + Password |
| Doctor Login | `files/doctor_auth.html` | `admin` / `admin123` |
| Grant Access | Patient Dashboard | Doctor ID: `1` |

---

## ✅ Next Steps

1. ✅ **System is ready to use!**
2. Configure Gmail App Password for OTP functionality
3. Test patient signup/login flow
4. Test doctor login with default credentials
5. Test granting doctor access from patient side
6. Test creating medical records from doctor side

---

**Happy Healthcare Management! 🏥**
