const SERVER_URL = 'http://localhost:5000';
const directAccessForm = document.getElementById('directAccessForm');
const consentPinForm = document.getElementById('consentPinForm');
const messageDiv = document.getElementById('message');
let tempPatientData = null;

// Direct access with Aadhaar/ABHA ID
if (directAccessForm) {
  directAccessForm.onsubmit = async function(e) {
    e.preventDefault();
    const patientId = document.getElementById('patientId').value.trim();
    const patientName = document.getElementById('patientName').value.trim();
    const patientMobile = document.getElementById('patientMobile').value.trim();
    
    if (!patientId || !patientName || !patientMobile) {
      showMessage('Please fill all fields.', 'error');
      return;
    }
    
    if (patientMobile.length !== 10) {
      showMessage('Mobile number must be 10 digits.', 'error');
      return;
    }
    
    showMessage('Creating your account...', 'info');
    try {
      const response = await fetch(`${SERVER_URL}/api/patient/direct-access`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          aayushman_id: patientId,
          name: patientName,
          mobile: patientMobile
        })
      });
      const data = await response.json();
      if (data.success) {
        // Store patient data temporarily
        tempPatientData = {
          patient_id: data.patient_id,
          name: data.name,
          aayushman_id: data.aayushman_id,
          is_new: data.is_new
        };
        
        // If new user, show consent PIN setup
        if (data.is_new) {
          showMessage('Account created! Now set your Consent PIN.', 'success');
          directAccessForm.style.display = 'none';
          consentPinForm.style.display = 'block';
        } else {
          // Existing user, redirect to dashboard
          localStorage.setItem('patientId', data.patient_id);
          localStorage.setItem('patientName', data.name);
          localStorage.setItem('aayushmanId', data.aayushman_id);
          showMessage('Welcome back! Redirecting...', 'success');
          setTimeout(() => window.location.href = 'patientdashboard.html', 1000);
        }
      } else {
        showMessage(data.message || 'Failed to access dashboard.', 'error');
      }
    } catch (error) {
      showMessage('Unable to connect to server.', 'error');
    }
  };
}

// Consent PIN setup
if (consentPinForm) {
  consentPinForm.onsubmit = async function(e) {
    e.preventDefault();
    const consentPin = document.getElementById('consentPin').value.trim();
    const confirmPin = document.getElementById('confirmConsentPin').value.trim();
    
    if (consentPin.length !== 4 || confirmPin.length !== 4) {
      showMessage('PIN must be exactly 4 digits.', 'error');
      return;
    }
    
    if (!/^\d{4}$/.test(consentPin)) {
      showMessage('PIN must contain only numbers.', 'error');
      return;
    }
    
    if (consentPin !== confirmPin) {
      showMessage('PINs do not match. Please try again.', 'error');
      return;
    }
    
    showMessage('Setting up your Consent PIN...', 'info');
    try {
      const response = await fetch(`${SERVER_URL}/api/patient/set-consent-pin`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          patient_id: tempPatientData.patient_id,
          consent_pin: consentPin
        })
      });
      const data = await response.json();
      if (data.success) {
        localStorage.setItem('patientId', tempPatientData.patient_id);
        localStorage.setItem('patientName', tempPatientData.name);
        localStorage.setItem('aayushmanId', tempPatientData.aayushman_id);
        showMessage('✅ Consent PIN set successfully! Redirecting...', 'success');
        setTimeout(() => window.location.href = 'patientdashboard.html', 1500);
      } else {
        showMessage(data.message || 'Failed to set Consent PIN.', 'error');
      }
    } catch (error) {
      showMessage('Unable to connect to server.', 'error');
    }
  };
}

// Legacy code below for backwards compatibility
const loginForm = document.getElementById('loginForm');
const emailForm = document.getElementById('emailForm');
const otpForm = document.getElementById('otpForm');
const passwordForm = document.getElementById('passwordForm');
const resendOtpBtn = document.getElementById('resendOtpBtn');
let currentEmail = '';
let isNewUser = false;

// Regular login with email and password
loginForm.onsubmit = async function(e) {
  e.preventDefault();
  const email = document.getElementById('loginEmail').value.trim();
  const password = document.getElementById('loginPassword').value;
  
  if (!email || !password) {
    showMessage('Please enter both email and password.', 'error');
    return;
  }
  
  showMessage('Logging in...', 'info');
  try {
    const response = await fetch(`${SERVER_URL}/api/patient/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await response.json();
    if (data.success) {
      localStorage.setItem('patientId', data.patient_id);
      localStorage.setItem('patientEmail', data.email);
      localStorage.setItem('patientName', data.name);
      showMessage('Login successful!', 'success');
      setTimeout(() => window.location.href = 'patientdashboard.html', 1000);
    } else {
      showMessage(data.message || 'Invalid credentials.', 'error');
    }
  } catch (error) {
    showMessage('Unable to connect to server.', 'error');
  }
};

// Send OTP for signup
emailForm.onsubmit = async function(e) {
  e.preventDefault();
  currentEmail = document.getElementById('email').value.trim();
  if (!currentEmail) {
    showMessage('Please enter your email.', 'error');
    return;
  }
  
  await sendOTP(currentEmail);
};

async function sendOTP(email) {
  showMessage('Sending OTP...', 'info');
  try {
    console.log('Sending OTP request for email:', email);
    const response = await fetch(`${SERVER_URL}/api/patient/send-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email })
    });
    
    console.log('Send OTP response status:', response.status);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    console.log('Send OTP response data:', data);
    
    if (data.success) {
      showMessage('OTP sent to your email. Check your inbox!', 'success');
      loginForm.style.display = 'none';
      emailForm.style.display = 'none';
      otpForm.style.display = '';
    } else {
      showMessage(data.message || 'Failed to send OTP.', 'error');
    }
  } catch (error) {
    console.error('Error sending OTP:', error);
    showMessage(`Unable to connect to server. Error: ${error.message}`, 'error');
  }
}

// Verify OTP
otpForm.onsubmit = async function(e) {
  e.preventDefault();
  const otp = document.getElementById('otp').value.trim();
  if (!otp || otp.length !== 6) {
    showMessage('Please enter a valid 6-digit OTP.', 'error');
    return;
  }
  
  showMessage('Verifying OTP...', 'info');
  try {
    console.log('Sending OTP verification request...', { email: currentEmail, otp });
    const response = await fetch(`${SERVER_URL}/api/patient/verify-otp`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: currentEmail, otp })
    });
    
    console.log('Response status:', response.status);
    console.log('Response ok:', response.ok);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    console.log('Response data:', data);
    
    if (data.success) {
      // Check if user has a password set
      if (!data.name || data.name === 'New Patient') {
        // New user - need to set password
        isNewUser = true;
        showMessage('OTP verified! Please set your password.', 'success');
        otpForm.style.display = 'none';
        passwordForm.style.display = '';
      } else {
        // Existing user - login directly
        localStorage.setItem('patientId', data.patient_id);
        localStorage.setItem('patientEmail', data.email);
        localStorage.setItem('patientName', data.name);
        showMessage('Login successful!', 'success');
        setTimeout(() => window.location.href = 'patientdashboard.html', 1000);
      }
    } else {
      showMessage(data.message || 'Invalid OTP.', 'error');
    }
  } catch (error) {
    console.error('Error verifying OTP:', error);
    showMessage(`Unable to connect to server. Error: ${error.message}`, 'error');
  }
};

// Set password for new users
passwordForm.onsubmit = async function(e) {
  e.preventDefault();
  const name = document.getElementById('userName').value.trim();
  const password = document.getElementById('newPassword').value;
  const confirmPassword = document.getElementById('confirmPassword').value;
  
  if (!name) {
    showMessage('Please enter your full name.', 'error');
    return;
  }
  
  if (password !== confirmPassword) {
    showMessage('Passwords do not match.', 'error');
    return;
  }
  
  if (password.length < 6) {
    showMessage('Password must be at least 6 characters.', 'error');
    return;
  }
  
  showMessage('Setting up your account...', 'info');
  try {
    const response = await fetch(`${SERVER_URL}/api/patient/set-password`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        email: currentEmail, 
        password: password,
        name: name
      })
    });
    const data = await response.json();
    if (data.success) {
      localStorage.setItem('patientId', data.patient_id);
      localStorage.setItem('patientEmail', currentEmail);
      localStorage.setItem('patientName', name);
      showMessage('Registration complete! Redirecting...', 'success');
      setTimeout(() => window.location.href = 'patientdashboard.html', 1500);
    } else {
      showMessage(data.message || 'Failed to set password.', 'error');
    }
  } catch (error) {
    showMessage('Unable to connect to server.', 'error');
  }
};

// Resend OTP
resendOtpBtn.onclick = async function() {
  resendOtpBtn.disabled = true;
  await sendOTP(currentEmail);
  setTimeout(() => {
    resendOtpBtn.disabled = false;
  }, 30000); // Re-enable after 30 seconds
};

function showMessage(msg, type) {
  messageDiv.textContent = msg;
  messageDiv.className = `message ${type}`;
}
