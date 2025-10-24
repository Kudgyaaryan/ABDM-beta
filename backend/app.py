from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime, timedelta
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Secret key for session management
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'

# Configure CORS - Method 1: Using flask-cors
CORS(app, resources={r"/*": {"origins": "*"}})

# Configure CORS - Method 2: Manual headers (as backup)
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Email configuration
EMAIL_ADDRESS = 'butisitvsauce@gmail.com'  # Your Gmail address
EMAIL_PASSWORD = 'swxvzkzsxcxybhid'  # Replace with your 16-char App Password (no spaces!)

# OTP storage (in production, use Redis or database)
otp_storage = {}

# Create necessary directories
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
PATIENTS_DIR = os.path.join(DATA_DIR, 'patients')

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(PATIENTS_DIR):
    os.makedirs(PATIENTS_DIR)

# Database Models
class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    patients = db.relationship('Patient', backref='doctor', lazy=True)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    contact = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(120))  # For storing hashed passwords
    consent_pin = db.Column(db.String(4))  # 4-digit PIN for consent approval
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    records = db.relationship('MedicalRecord', backref='patient', lazy=True)

class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'))
    diagnosis_type = db.Column(db.String(100))
    symptoms = db.Column(db.Text)
    prescription = db.Column(db.Text)
    follow_up = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Create database tables
with app.app_context():
    db.create_all()
    # Create default doctor if not exists
    if not Doctor.query.filter_by(username='admin').first():
        default_doctor = Doctor(
            username='admin',
            password='admin123',
            name='Dr. John Smith'
        )
        db.session.add(default_doctor)
        db.session.commit()

# Helper function to send OTP email
def send_otp_email(recipient_email, otp):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = recipient_email
        msg['Subject'] = 'Your OTP for Cove Healthcare'
        
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Your OTP Code</h2>
                <p>Your One-Time Password (OTP) for Cove Healthcare is:</p>
                <h1 style="color: #ff007f; font-size: 32px;">{otp}</h1>
                <p>This code will expire in 10 minutes.</p>
                <p>If you didn't request this code, please ignore this email.</p>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False

@app.route('/api/patient/send-otp', methods=['POST', 'OPTIONS'])
def send_otp():
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        response = jsonify({'success': True})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    data = request.get_json()
    email = data.get('email')
    
    print(f"[DEBUG] Send OTP request - Email: {email}")
    
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'})
    
    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    
    print(f"[DEBUG] Generated OTP: {otp} for email: {email}")
    
    # Store OTP with expiration time (10 minutes)
    otp_storage[email] = {
        'otp': otp,
        'expires_at': datetime.now() + timedelta(minutes=10),
        'attempts': 0
    }
    
    print(f"[DEBUG] OTP stored. Current storage: {otp_storage}")
    
    # Send OTP via email
    if send_otp_email(email, otp):
        print(f"[DEBUG] OTP email sent successfully to {email}")
        return jsonify({'success': True, 'message': 'OTP sent successfully'})
    else:
        print(f"[DEBUG] Failed to send OTP email to {email}")
        return jsonify({'success': False, 'message': 'Failed to send OTP. Please check your email.'})

@app.route('/api/patient/verify-otp', methods=['POST', 'OPTIONS'])
def verify_otp():
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        response = jsonify({'success': True})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    
    try:
        data = request.get_json()
        email = data.get('email')
        otp = data.get('otp')
        
        print(f"[DEBUG] Verify OTP request - Email: {email}, OTP: {otp}")
        print(f"[DEBUG] Current OTP storage keys: {list(otp_storage.keys())}")
        print(f"[DEBUG] OTP storage contents: {otp_storage}")
        
        if not email or not otp:
            return jsonify({'success': False, 'message': 'Email and OTP are required'})
        
        # Check if OTP exists
        if email not in otp_storage:
            print(f"[DEBUG] Email '{email}' not found in OTP storage!")
            return jsonify({'success': False, 'message': 'OTP not found. Please request a new one.'})
        
        stored_data = otp_storage[email]
        
        # Check if OTP has expired
        if datetime.now() > stored_data['expires_at']:
            del otp_storage[email]
            return jsonify({'success': False, 'message': 'OTP has expired. Please request a new one.'})
        
        # Check if too many attempts
        if stored_data['attempts'] >= 3:
            del otp_storage[email]
            return jsonify({'success': False, 'message': 'Too many failed attempts. Please request a new OTP.'})
        
        # Verify OTP
        if stored_data['otp'] == otp:
            # OTP is correct, clear it from storage
            del otp_storage[email]
            
            # Check if patient already exists
            patient = Patient.query.filter_by(email=email).first()
            
            if not patient:
                # Create new patient
                timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                random_num = os.urandom(3).hex()
                patient_id = f"P{timestamp}{random_num}"
                
                patient = Patient(
                    patient_id=patient_id,
                    name='New Patient',
                    email=email,
                    doctor_id=1  # Assign to default doctor
                )
                
                # Create patient directory
                patient_dir = os.path.join(PATIENTS_DIR, patient_id)
                if not os.path.exists(patient_dir):
                    os.makedirs(patient_dir)
                
                db.session.add(patient)
                db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'OTP verified successfully',
                'patient_id': patient.patient_id,
                'email': patient.email,
                'name': patient.name
            })
        else:
            # Increment attempts
            stored_data['attempts'] += 1
            return jsonify({'success': False, 'message': 'Invalid OTP. Please try again.'})
            
    except Exception as e:
        print(f"[ERROR] Exception in verify_otp: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/patient/direct-access', methods=['POST', 'OPTIONS'])
def direct_access():
    """Direct patient access with Aadhaar/ABHA ID - No OTP needed"""
    if request.method == 'OPTIONS':
        response = jsonify({'success': True})
        return response
    
    try:
        data = request.get_json()
        aayushman_id = data.get('aayushman_id')
        name = data.get('name')
        mobile = data.get('mobile')
        
        print(f"[DEBUG] Direct access request - Aayushman ID: {aayushman_id}, Name: {name}, Mobile: {mobile}")
        
        if not aayushman_id or not name or not mobile:
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        # Check if patient already exists with this Aayushman ID
        patient = Patient.query.filter_by(patient_id=aayushman_id).first()
        is_new = False
        
        if not patient:
            # Create new patient with Aayushman ID
            patient = Patient(
                patient_id=aayushman_id,  # Use Aayushman ID as patient_id
                name=name,
                contact=mobile,
                doctor_id=1  # Assign to default doctor
            )
            
            # Create patient directory
            patient_dir = os.path.join(PATIENTS_DIR, aayushman_id)
            if not os.path.exists(patient_dir):
                os.makedirs(patient_dir)
            
            db.session.add(patient)
            db.session.commit()
            is_new = True
            print(f"[DEBUG] New patient created with Aayushman ID: {aayushman_id}")
        else:
            # Update existing patient info
            patient.name = name
            patient.contact = mobile
            db.session.commit()
            print(f"[DEBUG] Existing patient updated: {aayushman_id}")
        
        return jsonify({
            'success': True,
            'message': 'Access granted',
            'patient_id': patient.patient_id,
            'name': patient.name,
            'aayushman_id': aayushman_id,
            'is_new': is_new
        })
        
    except Exception as e:
        print(f"[ERROR] Exception in direct_access: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/patient/set-consent-pin', methods=['POST', 'OPTIONS'])
def set_consent_pin():
    """Set 4-digit consent PIN for approving access requests"""
    if request.method == 'OPTIONS':
        response = jsonify({'success': True})
        return response
    
    try:
        data = request.get_json()
        patient_id = data.get('patient_id')
        consent_pin = data.get('consent_pin')
        
        print(f"[DEBUG] Set consent PIN - Patient ID: {patient_id}, PIN: {consent_pin}")
        
        if not patient_id or not consent_pin:
            return jsonify({'success': False, 'message': 'Patient ID and consent PIN are required'})
        
        if len(consent_pin) != 4 or not consent_pin.isdigit():
            return jsonify({'success': False, 'message': 'Consent PIN must be exactly 4 digits'})
        
        patient = Patient.query.filter_by(patient_id=patient_id).first()
        if not patient:
            return jsonify({'success': False, 'message': 'Patient not found'})
        
        # Store consent PIN (in production, hash this)
        patient.consent_pin = consent_pin
        db.session.commit()
        
        print(f"[DEBUG] Consent PIN set successfully for patient: {patient_id}")
        
        return jsonify({
            'success': True,
            'message': 'Consent PIN set successfully'
        })
        
    except Exception as e:
        print(f"[ERROR] Exception in set_consent_pin: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/patient/set-password', methods=['POST'])
def set_password():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required'})
    
    patient = Patient.query.filter_by(email=email).first()
    if not patient:
        return jsonify({'success': False, 'message': 'Patient not found'})
    
    # Update patient details
    patient.password = password  # In production, hash this password
    if name:
        patient.name = name
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Password set successfully',
        'patient_id': patient.patient_id
    })

@app.route('/api/patient/login', methods=['POST'])
def patient_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required'})
    
    patient = Patient.query.filter_by(email=email, password=password).first()
    if patient:
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'patient_id': patient.patient_id,
            'name': patient.name,
            'email': patient.email
        })
    return jsonify({'success': False, 'message': 'Invalid credentials'})

@app.route('/api/doctor/login', methods=['POST'])
def doctor_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    doctor = Doctor.query.filter_by(username=username, password=password).first()
    if doctor:
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'doctor_id': doctor.id,
            'name': doctor.name
        })
    return jsonify({'success': False, 'message': 'Invalid credentials'})

@app.route('/api/request-access', methods=['POST'])
def request_access():
    data = request.get_json()
    patient_id = data.get('patient_id')
    doctor_id = data.get('doctor_id')
    
    if not patient_id or not doctor_id:
        return jsonify({'success': False, 'message': 'Missing patient_id or doctor_id'})
    
    # Create patient directory if it doesn't exist
    patient_dir = os.path.join(PATIENTS_DIR, patient_id)
    if not os.path.exists(patient_dir):
        os.makedirs(patient_dir)
    
    # Create or update patient record
    patient = Patient.query.filter_by(patient_id=patient_id).first()
    if not patient:
        patient = Patient(
            patient_id=patient_id,
            name='New Patient',  # Default name, can be updated later
            doctor_id=doctor_id
        )
        db.session.add(patient)
    else:
        patient.doctor_id = doctor_id
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Access request sent successfully'
    })

@app.route('/api/get-requests/<int:doctor_id>')
def get_requests(doctor_id):
    patients = Patient.query.filter_by(doctor_id=doctor_id).all()
    return jsonify({
        'success': True,
        'patients': [{
            'patient_id': p.patient_id,
            'name': p.name,
            'age': p.age,
            'gender': p.gender,
            'contact': p.contact,
            'email': p.email
        } for p in patients]
    })

@app.route('/api/create-record', methods=['POST'])
def create_record():
    data = request.get_json()
    patient_id = data.get('patient_id')
    doctor_id = data.get('doctor_id')
    diagnosis_type = data.get('diagnosis_type')
    symptoms = data.get('symptoms')
    prescription = data.get('prescription')
    follow_up = data.get('follow_up')
    
    if not all([patient_id, doctor_id, diagnosis_type, symptoms, prescription]):
        return jsonify({'success': False, 'message': 'Missing required fields'})
    
    # Get patient
    patient = Patient.query.filter_by(patient_id=patient_id).first()
    if not patient:
        return jsonify({'success': False, 'message': 'Patient not found'})
    
    # Create new record
    record = MedicalRecord(
        patient_id=patient.id,
        doctor_id=doctor_id,
        diagnosis_type=diagnosis_type,
        symptoms=symptoms,
        prescription=prescription,
        follow_up=follow_up
    )
    
    db.session.add(record)
    db.session.commit()
    
    # Save to file
    patient_dir = os.path.join(PATIENTS_DIR, patient_id)
    record_file = os.path.join(patient_dir, f'record_{record.id}.txt')
    
    with open(record_file, 'w') as f:
        f.write(f"Medical Record #{record.id}\n")
        f.write(f"Date: {record.created_at}\n")
        f.write(f"Diagnosis Type: {diagnosis_type}\n")
        f.write(f"Symptoms: {symptoms}\n")
        f.write(f"Prescription: {prescription}\n")
        if follow_up:
            f.write(f"Follow-up Instructions: {follow_up}\n")
    
    return jsonify({
        'success': True,
        'message': 'Record created successfully',
        'record': {
            'id': record.id,
            'diagnosis_type': record.diagnosis_type,
            'symptoms': record.symptoms,
            'prescription': record.prescription,
            'follow_up': record.follow_up,
            'created_at': record.created_at.isoformat()
        }
    })

@app.route('/api/get-records/<patient_id>')
def get_records(patient_id):
    patient = Patient.query.filter_by(patient_id=patient_id).first()
    if not patient:
        return jsonify({
            'success': True,
            'records': []
        })
    
    records = MedicalRecord.query.filter_by(patient_id=patient.id).order_by(MedicalRecord.created_at.desc()).all()
    return jsonify({
        'success': True,
        'records': [{
            'id': r.id,
            'diagnosis_type': r.diagnosis_type,
            'symptoms': r.symptoms,
            'prescription': r.prescription,
            'follow_up': r.follow_up,
            'created_at': r.created_at.isoformat()
        } for r in records]
    })

@app.route('/api/patient/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    patient = Patient.query.filter_by(patient_id=patient_id).first()
    if patient:
        return jsonify({
            'success': True,
            'patient': {
                'patient_id': patient.patient_id,
                'name': patient.name,
                'age': patient.age,
                'gender': patient.gender,
                'contact': patient.contact,
                'email': patient.email
            }
        })
    return jsonify({'success': False, 'message': 'Patient not found'})

@app.route('/api/patient/request-access', methods=['POST'])
def patient_request_access():
    # Generate a unique patient ID
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_num = os.urandom(3).hex()
    patient_id = f"P{timestamp}{random_num}"
    
    # Create patient directory
    patient_dir = os.path.join(PATIENTS_DIR, patient_id)
    if not os.path.exists(patient_dir):
        os.makedirs(patient_dir)
    
    # Create patient record
    patient = Patient(
        patient_id=patient_id,
        name='New Patient',  # Default name, can be updated later
        doctor_id=1  # Assign to default doctor
    )
    
    try:
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Access granted',
            'patient_id': patient_id
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to create patient record'
        })

@app.route('/api/doctor/<int:doctor_id>/remove-patient/<patient_id>', methods=['POST'])
def remove_patient_from_view(doctor_id, patient_id):
    try:
        # Find the patient
        patient = Patient.query.filter_by(patient_id=patient_id).first()
        if not patient:
            return jsonify({
                'success': False,
                'message': 'Patient not found'
            })

        # Check if the patient is assigned to this doctor
        if patient.doctor_id != doctor_id:
            return jsonify({
                'success': False,
                'message': 'Patient is not assigned to this doctor'
            })

        # Remove the doctor assignment (set to None)
        patient.doctor_id = None
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Patient removed from view successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to remove patient from view'
        })

if __name__ == '__main__':
    # Run the app explicitly on localhost to avoid network issues
    app.run(host='127.0.0.1', port=5000, debug=True) 