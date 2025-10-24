"""
Test Email Configuration Script
Run this to verify your Gmail App Password is working correctly
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# CONFIGURATION - Update these with your details
EMAIL_ADDRESS = 'butisitvsauce@gmail.com'  # Your Gmail address
EMAIL_PASSWORD = 'YOUR_APP_PASSWORD_HERE'  # Your 16-character App Password (no spaces!)
TEST_RECIPIENT = 'butisitvsauce@gmail.com'  # Send test email to yourself

def test_email_connection():
    """Test the Gmail SMTP connection and send a test email"""
    
    print("=" * 50)
    print("Gmail SMTP Connection Test")
    print("=" * 50)
    print(f"\nEmail Address: {EMAIL_ADDRESS}")
    print(f"Password Length: {len(EMAIL_PASSWORD)} characters")
    print(f"Test Recipient: {TEST_RECIPIENT}")
    print("\n" + "=" * 50)
    
    try:
        print("\n[1/5] Creating email message...")
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = TEST_RECIPIENT
        msg['Subject'] = 'Test Email - Healthcare Portal'
        
        body = """
        <html>
            <body>
                <h2>✅ Email Configuration Test Successful!</h2>
                <p>Your Gmail App Password is configured correctly.</p>
                <p>The OTP system should now work properly.</p>
            </body>
        </html>
        """
        msg.attach(MIMEText(body, 'html'))
        print("✓ Email message created")
        
        print("\n[2/5] Connecting to Gmail SMTP server...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        print("✓ Connected to smtp.gmail.com:587")
        
        print("\n[3/5] Starting TLS encryption...")
        server.starttls()
        print("✓ TLS encryption started")
        
        print("\n[4/5] Logging in with credentials...")
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        print("✓ Login successful!")
        
        print("\n[5/5] Sending test email...")
        server.send_message(msg)
        print("✓ Email sent successfully!")
        
        server.quit()
        
        print("\n" + "=" * 50)
        print("🎉 SUCCESS! Email configuration is working!")
        print("=" * 50)
        print("\nCheck your inbox for the test email.")
        print("You can now use the OTP system in your application.")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print("\n" + "=" * 50)
        print("❌ AUTHENTICATION FAILED")
        print("=" * 50)
        print(f"\nError: {e}")
        print("\nPossible causes:")
        print("1. App Password is incorrect")
        print("2. App Password has spaces (remove all spaces!)")
        print("3. Wrong email address")
        print("4. 2-Step Verification not enabled on Google Account")
        print("5. App Password expired or revoked")
        print("\nSolution:")
        print("1. Go to https://myaccount.google.com/security")
        print("2. Enable 2-Step Verification")
        print("3. Go to https://myaccount.google.com/apppasswords")
        print("4. Generate a NEW App Password")
        print("5. Copy the 16-character code (remove spaces)")
        print("6. Update EMAIL_PASSWORD in this script")
        return False
        
    except smtplib.SMTPException as e:
        print("\n" + "=" * 50)
        print("❌ SMTP ERROR")
        print("=" * 50)
        print(f"\nError: {e}")
        print("\nCheck your internet connection and try again.")
        return False
        
    except Exception as e:
        print("\n" + "=" * 50)
        print("❌ UNEXPECTED ERROR")
        print("=" * 50)
        print(f"\nError: {e}")
        return False

if __name__ == "__main__":
    print("\n⚠️  Before running this test:")
    print("1. Update EMAIL_ADDRESS with your Gmail")
    print("2. Update EMAIL_PASSWORD with your App Password (16 chars, no spaces)")
    print("3. Make sure 2-Step Verification is enabled")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    input()
    
    test_email_connection()
