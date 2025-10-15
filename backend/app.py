from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime

app = Flask(__name__)
# Configure CORS to allow all origins
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///healthcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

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
    email = db.Column(db.String(120))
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
    # Run the app on all network interfaces
    app.run(host='0.0.0.0', port=5000, debug=True) 