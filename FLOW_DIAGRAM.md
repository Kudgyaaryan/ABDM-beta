# System Flow Diagram

## 🎯 Complete User Journey

```
┌─────────────────────────────────────────────────────────────────┐
│                        INDEX.HTML                                │
│                    (Landing Page)                                │
│                                                                  │
│  [Get Started] [Patient Login] [Doctor Login]                   │
└──────────────────┬────────────────────┬─────────────────────────┘
                   │                    │
                   │                    │
        ┌──────────▼─────────┐    ┌────▼──────────────┐
        │  PATIENT FLOW      │    │   DOCTOR FLOW     │
        └──────────┬─────────┘    └────┬──────────────┘
                   │                    │
                   │                    │
    ┌──────────────▼────────────────┐   │
    │ patient_auth.html             │   │
    │ (Login/Signup Page)           │   │
    │                               │   │
    │ Option 1: LOGIN               │   │
    │  • Enter Email                │   │
    │  • Enter Password             │   │
    │  • Click Login ──────────────┐│   │
    │                               ││   │
    │ Option 2: SIGNUP WITH OTP     ││   │
    │  • Enter Email                ││   │
    │  • Click Send OTP             ││   │
    │  • Receive 6-digit OTP        ││   │
    │  • Enter OTP & Verify         ││   │
    │  • Set Name & Password        ││   │
    │  • Complete Registration ─────┤│   │
    └───────────────────────────────┘│   │
                                     │   │
                   ┌─────────────────┘   │
                   │                     │
    ┌──────────────▼────────────────┐    │
    │ PATIENT DASHBOARD             │    │
    │                               │    │
    │ Your Patient ID: P202510...   │    │
    │                               │    │
    │ Actions:                      │    │
    │  • View Medical Records       │    │
    │  • View Prescriptions         │    │
    │  • Grant Doctor Access ───────┼────┼───┐
    │  • Appointments               │    │   │
    │  • Billing                    │    │   │
    └───────────────────────────────┘    │   │
                                         │   │
                                         │   │
                           ┌─────────────▼───▼──────────┐
                           │ doctor_auth.html            │
                           │ (Doctor Login Page)         │
                           │                             │
                           │  • Username: admin          │
                           │  • Password: admin123       │
                           │  • Click Login              │
                           └──────────────┬──────────────┘
                                          │
                           ┌──────────────▼──────────────┐
                           │ DOCTOR DASHBOARD            │
                           │ (doctor-dashboard.html)     │
                           │                             │
                           │ Welcome, Dr. John Smith!    │
                           │ Doctor ID: 1                │
                           │                             │
                           │ Patients with Access:       │
                           │ ┌─────────────────────────┐ │
                           │ │ • P20251015120936...    │ │
                           │ │   Name: John Doe        │ │
                           │ │   [View Records]        │ │
                           │ │   [Create Record]       │ │
                           │ └─────────────────────────┘ │
                           │ ┌─────────────────────────┐ │
                           │ │ • P20251015120942...    │ │
                           │ │   Name: Jane Smith      │ │
                           │ │   [View Records]        │ │
                           │ │   [Create Record]       │ │
                           │ └─────────────────────────┘ │
                           └─────────────────────────────┘
```

## 🔄 Access Granting Flow

```
┌───────────────────────────────────────────────────────────────────┐
│                   HOW DOCTORS GET ACCESS                           │
└───────────────────────────────────────────────────────────────────┘

    PATIENT SIDE                            BACKEND                        DOCTOR SIDE

1. Patient logs in                    
   ↓                                  
2. Gets Patient ID                    
   (e.g., P20251015120936fb504d)      
   ↓                                  
3. Goes to "Grant Access" page        
   ↓                                  
4. Enters Doctor ID: 1  ──────────→  API: /api/request-access
   ↓                                      ↓
5. Clicks "Request Access"                • Links Patient to Doctor
   ↓                                      • Updates database
   ↓                                      ↓
6. ✅ Access Granted!                     • Patient.doctor_id = 1
                                          ↓
                                     Doctor can now see patient ──→  7. Doctor logs in
                                                                         ↓
                                                                     8. Sees patient in list
                                                                         ↓
                                                                     9. Can view/create records
```

## 🔐 Authentication Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    PATIENT AUTHENTICATION                        │
└─────────────────────────────────────────────────────────────────┘

METHOD 1: PASSWORD LOGIN
┌─────────────────────┐
│ Enter Email         │
│ Enter Password      │
└──────────┬──────────┘
           │
           ▼
    ┌──────────────┐
    │ Backend      │
    │ Validates    │───→ ✅ Success → Dashboard
    │ Credentials  │
    └──────────────┘───→ ❌ Fail → Error Message


METHOD 2: OTP SIGNUP
┌─────────────────────┐
│ Enter Email         │
│ Click Send OTP      │
└──────────┬──────────┘
           │
           ▼
    ┌──────────────────┐
    │ Backend          │
    │ • Generate OTP   │
    │ • Send Email     │
    └──────────┬───────┘
               │
               ▼
    ┌──────────────────┐
    │ Gmail SMTP       │
    │ Sends OTP        │───→ 📧 Email to Patient
    └──────────────────┘
               │
               ▼
    ┌──────────────────┐
    │ Patient enters   │
    │ 6-digit OTP      │
    └──────────┬───────┘
               │
               ▼
    ┌──────────────────┐
    │ Backend          │
    │ Verifies OTP     │
    └──────────┬───────┘
               │
         ┌─────┴─────┐
         │           │
    ✅ Valid      ❌ Invalid
         │           │
         ▼           ▼
    Set Password   Try Again
         │
         ▼
    Complete Setup
         │
         ▼
    🎉 Account Created!
```

## 📊 Database Relationships

```
┌─────────────────────┐
│      DOCTOR         │
│ ─────────────────── │
│ • id (PK)          │
│ • username         │────┐
│ • password         │    │
│ • name             │    │
└─────────────────────┘    │
                           │ One-to-Many
                           │
                           │
┌─────────────────────┐    │
│      PATIENT        │    │
│ ─────────────────── │    │
│ • id (PK)          │    │
│ • patient_id       │    │
│ • name             │    │
│ • email            │    │
│ • password         │    │
│ • doctor_id (FK)   │←───┘
└─────────┬───────────┘
          │ One-to-Many
          │
          │
┌─────────▼───────────┐
│  MEDICAL_RECORD     │
│ ─────────────────── │
│ • id (PK)          │
│ • patient_id (FK)  │
│ • doctor_id (FK)   │
│ • diagnosis_type   │
│ • symptoms         │
│ • prescription     │
│ • follow_up        │
│ • created_at       │
└─────────────────────┘
```

## 🎬 Quick Start Sequence

```
STEP 1: Start Backend
   ↓
   cd backend
   ↓
   python app.py
   ↓
   ✅ Server running on http://localhost:5000

STEP 2: Open Website
   ↓
   Open index.html in browser
   ↓
   ✅ Landing page loaded

STEP 3A: Patient Journey
   ↓
   Click "Get Started"
   ↓
   Enter email → Send OTP → Verify → Set Password
   ↓
   ✅ Patient Account Created

STEP 3B: Doctor Journey
   ↓
   Click "Doctor Login"
   ↓
   Username: admin | Password: admin123
   ↓
   ✅ Doctor Logged In

STEP 4: Connect Patient to Doctor
   ↓
   Patient: Grant Access → Enter Doctor ID: 1
   ↓
   ✅ Doctor can now manage patient records
```

## 🚦 Status Indicators

```
┌─────────────────────────────────────────┐
│  WHEN EVERYTHING IS WORKING:            │
├─────────────────────────────────────────┤
│ ✅ Backend server running               │
│ ✅ Database created automatically       │
│ ✅ Default doctor exists (ID: 1)        │
│ ✅ Patients can signup with OTP         │
│ ✅ Patients can login with password     │
│ ✅ Doctors can login                    │
│ ✅ Patients can grant access            │
│ ✅ Doctors can view/create records      │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  COMMON ISSUES:                          │
├─────────────────────────────────────────┤
│ ❌ OTP not received                     │
│    → Check Gmail App Password           │
│    → Check EMAIL_SETUP.md               │
│                                          │
│ ❌ Connection failed                    │
│    → Start backend server               │
│    → Check http://localhost:5000        │
│                                          │
│ ❌ Doctor can't see patient             │
│    → Patient must grant access first    │
│    → Use correct Doctor ID: 1           │
└─────────────────────────────────────────┘
```
