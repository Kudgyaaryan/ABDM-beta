# Email Setup Instructions for OTP Functionality

## Gmail App Password Setup

Since you're using Gmail (`butisitvsauce@gmail.com`), you need to generate an **App Password** for the Flask backend to send emails.

### Steps:

1. **Enable 2-Step Verification on your Google Account:**
   - Go to: https://myaccount.google.com/security
   - Click on "2-Step Verification" 
   - Follow the steps to enable it

2. **Generate an App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" as the app
   - Select "Other (Custom name)" as the device
   - Enter "Cove Healthcare" or any name
   - Click "Generate"
   - **Copy the 16-character password** (it will look like: `abcd efgh ijkl mnop`)

3. **Update the backend/app.py file:**
   - Open `backend/app.py`
   - Find this line:
     ```python
     EMAIL_PASSWORD = 'your-app-password-here'
     ```
   - Replace `'your-app-password-here'` with the 16-character App Password (remove spaces)
   - Example:
     ```python
     EMAIL_PASSWORD = 'abcdefghijklmnop'
     ```

4. **Save the file and restart the Flask server**

## Testing

After setup:
1. Start the Flask backend: `python backend/app.py`
2. Open `files/patient_auth.html` in a browser
3. Enter your email and click "Send OTP"
4. Check your email inbox for the OTP
5. Enter the OTP to verify

## Security Note

⚠️ **Never commit your App Password to GitHub!** 
- Consider using environment variables in production
- Add `backend/app.py` to `.gitignore` if it contains sensitive data
