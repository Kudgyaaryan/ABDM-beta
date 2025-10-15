// API endpoints
const API_BASE_URL = 'http://localhost:5000/api';

// Doctor login
async function doctorLogin(username, password) {
    try {
        const response = await fetch(`${API_BASE_URL}/doctor/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password })
        });
        return await response.json();
    } catch (error) {
        console.error('Login error:', error);
        throw error;
    }
}

// Add new patient
async function addNewPatient(patientData) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/new`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(patientData)
        });
        return await response.json();
    } catch (error) {
        console.error('Add patient error:', error);
        throw error;
    }
}

// Create medical record
async function createMedicalRecord(recordData) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/records`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(recordData)
        });
        return await response.json();
    } catch (error) {
        console.error('Create record error:', error);
        throw error;
    }
}

// Get patient list for doctor
async function getPatientList(doctorId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/list/${doctorId}`);
        return await response.json();
    } catch (error) {
        console.error('Get patient list error:', error);
        throw error;
    }
}

// Get patient records
async function getPatientRecords(patientId) {
    try {
        const response = await fetch(`${API_BASE_URL}/patient/records/${patientId}`);
        return await response.json();
    } catch (error) {
        console.error('Get patient records error:', error);
        throw error;
    }
}

// Form submission handlers
document.addEventListener('DOMContentLoaded', function() {
    // New patient form submission
    const newPatientForm = document.getElementById('newPatientForm');
    if (newPatientForm) {
        newPatientForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                patientId: document.getElementById('patientId').value,
                patientName: document.getElementById('patientName').value,
                patientAge: document.getElementById('patientAge').value,
                patientGender: document.getElementById('patientGender').value,
                patientContact: document.getElementById('patientContact').value,
                patientEmail: document.getElementById('patientEmail').value,
                doctorId: 1 // This should come from the logged-in doctor's session
            };

            try {
                const result = await addNewPatient(formData);
                if (result.success) {
                    alert('Patient record created successfully!');
                    window.location.href = 'docdash.html';
                } else {
                    alert('Error creating patient record');
                }
            } catch (error) {
                alert('Error creating patient record');
            }
        });
    }

    // Medical record form submission
    const medicalRecordForm = document.getElementById('medicalRecordForm');
    if (medicalRecordForm) {
        medicalRecordForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                patientId: document.getElementById('patientId').value,
                doctorId: 1, // This should come from the logged-in doctor's session
                diagnosisType: document.getElementById('diagnosisType').value,
                symptoms: document.getElementById('symptoms').value,
                prescription: document.getElementById('prescription').value,
                followUp: document.getElementById('followUp').value
            };

            try {
                const result = await createMedicalRecord(formData);
                if (result.success) {
                    alert('Medical record created successfully!');
                    window.location.href = 'docdash.html';
                } else {
                    alert('Error creating medical record');
                }
            } catch (error) {
                alert('Error creating medical record');
            }
        });
    }

    // Load patient list in doctor's dashboard
    const patientList = document.querySelector('.patient-table tbody');
    if (patientList) {
        loadPatientList();
    }

    // Load patient records in patient's medical records page
    const medicalRecords = document.getElementById('medicalRecords');
    if (medicalRecords) {
        loadPatientRecords();
    }
});

// Load patient list for doctor
async function loadPatientList() {
    try {
        const result = await getPatientList(1); // 1 is the doctor ID, should come from session
        if (result.success) {
            const tbody = document.querySelector('.patient-table tbody');
            tbody.innerHTML = result.patients.map(patient => `
                <tr>
                    <td>${patient.patient_id}</td>
                    <td>${patient.name}</td>
                    <td>${patient.age}</td>
                    <td>${patient.last_visit}</td>
                    <td>
                        <div class="action-buttons-small">
                            <button class="btn btn-primary" onclick="location.href='medicalrecord.html?patientId=${patient.id}'">New Record</button>
                            <button class="btn btn-secondary" onclick="viewPatientHistory(${patient.id})">View History</button>
                        </div>
                    </td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading patient list:', error);
    }
}

// Load patient records for patient view
async function loadPatientRecords() {
    try {
        // Get patient ID from URL or session
        const urlParams = new URLSearchParams(window.location.search);
        const patientId = urlParams.get('patientId') || 1; // Default to 1 for testing
        
        const result = await getPatientRecords(patientId);
        if (result.success) {
            const recordsContainer = document.getElementById('medicalRecords');
            
            if (result.records.length === 0) {
                recordsContainer.innerHTML = `
                    <div class="no-records">
                        <i class="fas fa-file-medical"></i>
                        <p>No medical records found</p>
                    </div>
                `;
                return;
            }

            recordsContainer.innerHTML = result.records.map(record => `
                <div class="record-card">
                    <div class="record-header">
                        <span class="record-type">${record.diagnosis_type}</span>
                        <span class="record-date">${record.created_at}</span>
                    </div>
                    <div class="record-content">
                        <div class="record-section">
                            <h3>Symptoms and Diagnosis</h3>
                            <p>${record.symptoms}</p>
                        </div>
                        <div class="record-section">
                            <h3>Prescription</h3>
                            <p>${record.prescription}</p>
                        </div>
                        ${record.follow_up ? `
                            <div class="record-section">
                                <h3>Follow-up Instructions</h3>
                                <p>${record.follow_up}</p>
                            </div>
                        ` : ''}
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading patient records:', error);
        const recordsContainer = document.getElementById('medicalRecords');
        recordsContainer.innerHTML = `
            <div class="no-records">
                <i class="fas fa-exclamation-circle"></i>
                <p>Error loading medical records. Please try again later.</p>
            </div>
        `;
    }
}

// View patient history (for doctor)
async function viewPatientHistory(patientId) {
    try {
        const result = await getPatientRecords(patientId);
        if (result.success) {
            // Create a modal to display records
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.innerHTML = `
                <div class="modal-content">
                    <span class="close">&times;</span>
                    <h2>Patient History</h2>
                    <div class="medical-records">
                        ${result.records.map(record => `
                            <div class="record-card">
                                <div class="record-header">
                                    <span class="record-type">${record.diagnosis_type}</span>
                                    <span class="record-date">${record.created_at}</span>
                                </div>
                                <div class="record-content">
                                    <div class="record-section">
                                        <h3>Symptoms and Diagnosis</h3>
                                        <p>${record.symptoms}</p>
                                    </div>
                                    <div class="record-section">
                                        <h3>Prescription</h3>
                                        <p>${record.prescription}</p>
                                    </div>
                                    ${record.follow_up ? `
                                        <div class="record-section">
                                            <h3>Follow-up Instructions</h3>
                                            <p>${record.follow_up}</p>
                                        </div>
                                    ` : ''}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
            document.body.appendChild(modal);

            // Add modal styles
            const style = document.createElement('style');
            style.textContent = `
                .modal {
                    display: block;
                    position: fixed;
                    z-index: 1000;
                    left: 0;
                    top: 0;
                    width: 100%;
                    height: 100%;
                    background-color: rgba(0,0,0,0.5);
                }
                .modal-content {
                    background-color: #fefefe;
                    margin: 5% auto;
                    padding: 20px;
                    border-radius: 10px;
                    width: 80%;
                    max-width: 800px;
                    max-height: 80vh;
                    overflow-y: auto;
                }
                .close {
                    color: #aaa;
                    float: right;
                    font-size: 28px;
                    font-weight: bold;
                    cursor: pointer;
                }
                .close:hover {
                    color: #333;
                }
            `;
            document.head.appendChild(style);

            // Close modal functionality
            const closeBtn = modal.querySelector('.close');
            closeBtn.onclick = function() {
                modal.remove();
            }
            window.onclick = function(event) {
                if (event.target == modal) {
                    modal.remove();
                }
            }
        }
    } catch (error) {
        console.error('Error loading patient history:', error);
        alert('Error loading patient history');
    }
} 