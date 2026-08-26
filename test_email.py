#!/usr/bin/env python3
"""
Test script to verify Flask-Mail configuration
"""
import os
from flask import Flask
from flask_mail import Mail, Message

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Loaded .env file")
except ImportError:
    print("⚠️  python-dotenv not installed, using system environment variables")

app = Flask(__name__)

# Flask-Mail Configuration
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USE_SSL'] = os.environ.get('MAIL_USE_SSL', 'False').lower() == 'true'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your_app_password')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', f'DigiWill <{app.config["MAIL_USERNAME"]}>')

mail = Mail(app)

def test_email_config():
    print("=== Flask-Mail Configuration Test ===")
    print(f"MAIL_SERVER: {app.config['MAIL_SERVER']}")
    print(f"MAIL_PORT: {app.config['MAIL_PORT']}")
    print(f"MAIL_USE_TLS: {app.config['MAIL_USE_TLS']}")
    print(f"MAIL_USE_SSL: {app.config['MAIL_USE_SSL']}")
    print(f"MAIL_USERNAME: {app.config['MAIL_USERNAME']}")
    print(f"MAIL_PASSWORD: {'*' * len(app.config['MAIL_PASSWORD']) if app.config['MAIL_PASSWORD'] != 'your_app_password' else 'NOT SET'}")
    print(f"MAIL_DEFAULT_SENDER: {app.config['MAIL_DEFAULT_SENDER']}")
    print()

    # Check if credentials are set
    if app.config['MAIL_USERNAME'] == 'your_email@gmail.com' or app.config['MAIL_PASSWORD'] == 'your_app_password':
        print("❌ ERROR: Email credentials are not configured!")
        print("Please set the following environment variables:")
        print("  MAIL_USERNAME=your_actual_email@gmail.com")
        print("  MAIL_PASSWORD=your_gmail_app_password")
        print("  MAIL_SERVER=smtp.gmail.com (default)")
        print("  MAIL_PORT=587 (default)")
        return False

    # Try to send a test email
    try:
        with app.app_context():
            msg = Message(
                subject="Test Email from DigiWill",
                recipients=[app.config['MAIL_USERNAME']],
                html="<h1>Test Email</h1><p>This is a test email from your DigiWill application. Your email system is working correctly!</p>"
            )
            mail.send(msg)
        print(f"✅ Test email sent successfully to {app.config['MAIL_USERNAME']}!")
        return True
    except Exception as e:
        print(f"❌ Email sending failed: {e}")
        return False

if __name__ == "__main__":
    test_email_config()