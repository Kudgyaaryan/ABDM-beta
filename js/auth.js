const SERVER_URL = 'http://localhost:5000';
const patientTab = document.getElementById('patientTab');
const doctorTab = document.getElementById('doctorTab');
const formTitle = document.getElementById('formTitle');
const patientIdGroup = document.getElementById('patientIdGroup');
const doctorUsernameGroup = document.getElementById('doctorUsernameGroup');
const doctorPasswordGroup = document.getElementById('doctorPasswordGroup');
const loginBtn = document.getElementById('loginBtn');
const requestAccessBtn = document.getElementById('requestAccessBtn');
const messageDiv = document.getElementById('message');
let currentMode = 'patient';

patientTab.onclick = () => {
  currentMode = 'patient';
  patientTab.classList.add('active');
  doctorTab.classList.remove('active');
  formTitle.textContent = 'Patient Login';
  patientIdGroup.style.display = '';
  doctorUsernameGroup.style.display = 'none';
  doctorPasswordGroup.style.display = 'none';
  loginBtn.textContent = 'Login';
  requestAccessBtn.style.display = '';
  messageDiv.textContent = '';
  messageDiv.className = 'message';
};

doctorTab.onclick = () => {
  currentMode = 'doctor';
  doctorTab.classList.add('active');
  patientTab.classList.remove('active');
  formTitle.textContent = 'Doctor Login';
  patientIdGroup.style.display = 'none';
  doctorUsernameGroup.style.display = '';
  doctorPasswordGroup.style.display = '';
  loginBtn.textContent = 'Login';
  requestAccessBtn.style.display = 'none';
  messageDiv.textContent = '';
  messageDiv.className = 'message';
};

document.getElementById('authForm').onsubmit = async function(e) {
  e.preventDefault();
  messageDiv.textContent = '';
  messageDiv.className = 'message';
  if (currentMode === 'patient') {
    const patientId = document.getElementById('patientId').value.trim();
    if (!patientId) {
      showMessage('Please enter your Patient ID.', 'error');
      return;
    }
    try {
      const response = await fetch(`${SERVER_URL}/api/patient/${patientId}`);
      const data = await response.json();
      if (data.success) {
        localStorage.setItem('patientId', patientId);
        showMessage('Login successful!', 'success');
        setTimeout(() => window.location.href = 'patientdashboard.html', 1000);
      } else {
        showMessage('Invalid Patient ID.', 'error');
      }
    } catch (error) {
      showMessage('Unable to connect to server.', 'error');
    }
  } else {
    const username = document.getElementById('doctorUsername').value.trim();
    const password = document.getElementById('doctorPassword').value;
    if (!username || !password) {
      showMessage('Please enter username and password.', 'error');
      return;
    }
    try {
      const response = await fetch(`${SERVER_URL}/api/doctor/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      const data = await response.json();
      if (data.success) {
        localStorage.setItem('doctorId', data.doctor_id);
        localStorage.setItem('doctorName', data.name);
        showMessage('Login successful!', 'success');
        setTimeout(() => window.location.href = 'docdash.html', 1000);
      } else {
        showMessage(data.message || 'Invalid credentials.', 'error');
      }
    } catch (error) {
      showMessage('Unable to connect to server.', 'error');
    }
  }
};

requestAccessBtn.onclick = async function() {
  requestAccessBtn.disabled = true;
  showMessage('Requesting access...', 'info');
  try {
    const response = await fetch(`${SERVER_URL}/api/patient/request-access`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: 'New Patient',
        age: null,
        gender: null,
        contact: null,
        email: null
      })
    });
    const data = await response.json();
    if (data.success && data.patient_id) {
      localStorage.setItem('patientId', data.patient_id);
      showMessage(`Access granted! Your Patient ID is: ${data.patient_id}`, 'success');
      setTimeout(() => window.location.href = 'patientdashboard.html', 2000);
    } else {
      showMessage(data.message || 'Failed to get access.', 'error');
    }
  } catch (error) {
    showMessage('Unable to connect to server.', 'error');
  }
  requestAccessBtn.disabled = false;
};

function showMessage(msg, type) {
  messageDiv.textContent = msg;
  messageDiv.className = `message ${type}`;
}
