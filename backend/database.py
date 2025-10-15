import sqlite3
import os
from datetime import datetime

# Get the absolute path to the backend directory
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BACKEND_DIR, 'data')
PATIENTS_DIR = os.path.join(DATA_DIR, 'patients')

def init_db():
    # Create database directory if it doesn't exist
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    # Create patients directory if it doesn't exist
    if not os.path.exists(PATIENTS_DIR):
        os.makedirs(PATIENTS_DIR)
    
    # Connect to SQLite database
    conn = sqlite3.connect(os.path.join(DATA_DIR, 'healthcare.db'))
    cursor = conn.cursor()

    # Create patients table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        contact TEXT,
        email TEXT,
        doctor_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create medical_records table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS medical_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor_id INTEGER,
        diagnosis_type TEXT NOT NULL,
        symptoms TEXT,
        prescription TEXT,
        follow_up TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES patients (id)
    )
    ''')

    # Create doctors table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Insert default doctor if not exists
    cursor.execute('SELECT * FROM doctors WHERE username = ?', ('admin',))
    if not cursor.fetchone():
        cursor.execute('''
        INSERT INTO doctors (username, password, name)
        VALUES (?, ?, ?)
        ''', ('admin', 'admin123', 'Dr. John Smith'))

    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(os.path.join(DATA_DIR, 'healthcare.db'))
    conn.row_factory = sqlite3.Row
    return conn

def create_patient_directory(patient_id):
    """Create a directory for storing patient's medical records"""
    try:
        patient_dir = os.path.join(PATIENTS_DIR, patient_id)
        if not os.path.exists(patient_dir):
            os.makedirs(patient_dir)
            # Create an info.txt file with patient details
            info_file = os.path.join(patient_dir, 'info.txt')
            with open(info_file, 'w') as f:
                f.write(f"Patient ID: {patient_id}\n")
                f.write(f"Created at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        return patient_dir
    except Exception as e:
        print(f"Error creating patient directory: {str(e)}")
        raise

def save_medical_record(patient_id, record_data):
    """Save medical record to both database and file system"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Get patient's internal ID from patient_id
        cursor.execute('SELECT id FROM patients WHERE patient_id = ?', (patient_id,))
        patient = cursor.fetchone()
        if not patient:
            return False, "Patient not found"
        
        internal_patient_id = patient['id']
        
        # Insert into database
        cursor.execute('''
        INSERT INTO medical_records 
        (patient_id, doctor_id, diagnosis_type, symptoms, prescription, follow_up)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            internal_patient_id,
            record_data['doctor_id'],
            record_data['diagnosis_type'],
            record_data['symptoms'],
            record_data['prescription'],
            record_data['follow_up']
        ))
        
        record_id = cursor.lastrowid
        
        # Create patient directory if it doesn't exist
        patient_dir = create_patient_directory(patient_id)
        
        # Save record to file
        record_file = os.path.join(patient_dir, f'record_{record_id}.txt')
        with open(record_file, 'w') as f:
            f.write(f"Medical Record #{record_id}\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Diagnosis Type: {record_data['diagnosis_type']}\n")
            f.write(f"Symptoms: {record_data['symptoms']}\n")
            f.write(f"Prescription: {record_data['prescription']}\n")
            if record_data['follow_up']:
                f.write(f"Follow-up Instructions: {record_data['follow_up']}\n")
        
        conn.commit()
        return True, "Record saved successfully"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def get_patient_records(patient_id):
    """Get all medical records for a patient"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Get patient's internal ID from patient_id
        cursor.execute('SELECT id FROM patients WHERE patient_id = ?', (patient_id,))
        patient = cursor.fetchone()
        if not patient:
            return False, "Patient not found"
        
        internal_patient_id = patient['id']
        
        cursor.execute('''
        SELECT * FROM medical_records 
        WHERE patient_id = ? 
        ORDER BY created_at DESC
        ''', (internal_patient_id,))
        records = cursor.fetchall()
        return True, records
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_patient_list(doctor_id):
    """Get all patients for a doctor"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
        SELECT * FROM patients 
        WHERE doctor_id = ? 
        ORDER BY created_at DESC
        ''', (doctor_id,))
        patients = cursor.fetchall()
        return True, patients
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def add_new_patient(patient_data):
    """Add a new patient to the system"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Check if patient_id already exists
        cursor.execute('SELECT * FROM patients WHERE patient_id = ?', (patient_data['patient_id'],))
        if cursor.fetchone():
            return False, "Patient ID already exists"
        
        cursor.execute('''
        INSERT INTO patients 
        (patient_id, name, age, gender, contact, email, doctor_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            patient_data['patient_id'],
            patient_data['patient_name'],
            patient_data['patient_age'],
            patient_data['patient_gender'],
            patient_data['patient_contact'],
            patient_data['patient_email'],
            patient_data['doctor_id']
        ))
        
        # Create patient directory
        create_patient_directory(patient_data['patient_id'])
        
        conn.commit()
        return True, "Patient added successfully"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()

def verify_doctor(username, password):
    """Verify doctor credentials"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT * FROM doctors WHERE username = ? AND password = ?',
                      (username, password))
        doctor = cursor.fetchone()
        return True if doctor else False
    finally:
        conn.close() 