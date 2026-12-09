#!/usr/bin/env python3
"""Test script to verify email credentials work"""

import os
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables
load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
MANAGER_EMAIL = os.getenv("MANAGER_EMAIL")

print("=" * 60)
print("EMAIL CONFIGURATION TEST")
print("=" * 60)
print(f"SMTP Server: {SMTP_SERVER}")
print(f"SMTP Port: {SMTP_PORT}")
print(f"Sender Email: {SENDER_EMAIL}")
print(f"Manager Email: {MANAGER_EMAIL}")
print(f"Password: {'*' * len(SENDER_PASSWORD) if SENDER_PASSWORD else 'NOT SET'}")
print("=" * 60)

if not SENDER_EMAIL or not SENDER_PASSWORD:
    print("❌ ERROR: SENDER_EMAIL or SENDER_PASSWORD not configured in .env")
    exit(1)

try:
    print("\n📧 Attempting to send test email...")
    
    # Create test email
    message = MIMEMultipart("alternative")
    message["Subject"] = "✅ Test Email - Inventory System Works!"
    message["From"] = SENDER_EMAIL
    message["To"] = MANAGER_EMAIL
    
    html_body = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>✅ Email Configuration Successful!</h2>
            <p>If you received this email, your SMTP credentials are working correctly.</p>
            <p><strong>Sender:</strong> """ + SENDER_EMAIL + """</p>
            <p><strong>Recipient:</strong> """ + MANAGER_EMAIL + """</p>
            <hr>
            <p>This is a test email from the Inventory Management System.</p>
        </body>
    </html>
    """
    
    message.attach(MIMEText(html_body, "html"))
    
    # Send email
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        print(f"   🔐 Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        print(f"   ✅ Authentication successful!")
        
        server.sendmail(SENDER_EMAIL, MANAGER_EMAIL, message.as_string())
        print(f"   ✅ Email sent successfully to {MANAGER_EMAIL}!")
    
    print("\n" + "=" * 60)
    print("✅ SUCCESS! Email system is working correctly.")
    print("=" * 60)
    print(f"\n📧 Check your email: {MANAGER_EMAIL}")
    
except smtplib.SMTPAuthenticationError as e:
    print("\n❌ AUTHENTICATION ERROR:")
    print(f"   {str(e)}")
    print("\n   Possible causes:")
    print("   1. Wrong email/password combination")
    print("   2. App Password not properly generated")
    print("   3. 2-Step Verification not enabled on Gmail")
    
except smtplib.SMTPException as e:
    print(f"\n❌ SMTP ERROR: {str(e)}")
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
