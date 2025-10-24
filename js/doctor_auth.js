const SERVER_URL = 'http://localhost:5000';
const doctorLoginForm = document.getElementById('doctorLoginForm');
const messageDiv = document.getElementById('message');

doctorLoginForm.onsubmit = async function(e) {
  e.preventDefault();
  const username = document.getElementById('username').value.trim();
  const password = document.getElementById('password').value;
  if (!username || !password) {
    showMessage('Please enter username and password.', 'error');
    return;
  }
  showMessage('Logging in...', 'info');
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
};

function showMessage(msg, type) {
  messageDiv.textContent = msg;
  messageDiv.className = `message ${type}`;
}
