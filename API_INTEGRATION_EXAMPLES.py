#!/usr/bin/env python3
"""
Integration Guide: Will Status Email API
=========================================

This file contains JavaScript and cURL examples for integrating
the will status email functionality into the frontend.
"""

# JavaScript Example for Admin Panel
ADMIN_SEND_EMAIL_JS = """
// Function to send will status email from admin panel
async function sendWillStatusEmail() {
    const userId = document.getElementById('userId').value;
    const status = document.getElementById('status').value;
    const willTitle = document.getElementById('willTitle').value;
    const message = document.getElementById('message').value;
    
    try {
        const response = await fetch('/api/send-will-status-email', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: parseInt(userId),
                will_title: willTitle,
                status: status,
                message: message
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('✅ Email sent successfully!');
            console.log(result.message);
        } else {
            alert('❌ Failed to send email: ' + result.error);
            console.error(result.error);
        }
    } catch (error) {
        alert('❌ Error: ' + error.message);
        console.error('Fetch error:', error);
    }
}

// HTML for Admin Panel
const adminPanelHTML = `
<div class="email-panel">
    <h3>Send Will Status Email</h3>
    <form id="emailForm">
        <div class="form-group">
            <label for="userId">User ID:</label>
            <input type="number" id="userId" required>
        </div>
        
        <div class="form-group">
            <label for="willTitle">Will Title:</label>
            <input type="text" id="willTitle" placeholder="My Last Will and Testament">
        </div>
        
        <div class="form-group">
            <label for="status">Status:</label>
            <select id="status" required>
                <option value="draft">Draft</option>
                <option value="submitted">Submitted</option>
                <option value="pending">Pending</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
            </select>
        </div>
        
        <div class="form-group">
            <label for="message">Message:</label>
            <textarea id="message" rows="4" placeholder="Enter custom message..."></textarea>
        </div>
        
        <button type="button" onclick="sendWillStatusEmail()">Send Email</button>
    </form>
</div>
`;
"""

# JavaScript Example for User Dashboard
USER_REQUEST_STATUS_JS = """
// Function for user to request their will status email
async function requestWillStatusEmail() {
    try {
        const response = await fetch('/api/notify-will-status', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: 'Please send me my current will status'
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('✅ Status email sent to your inbox!', 'success');
        } else {
            showNotification('❌ Failed to send email: ' + result.error, 'error');
        }
    } catch (error) {
        showNotification('❌ Error: ' + error.message, 'error');
    }
}

// HTML for User Dashboard
const userDashboardHTML = `
<div class="status-section">
    <h3>Will Status</h3>
    <button onclick="requestWillStatusEmail()" class="btn-primary">
        📧 Email Me My Status
    </button>
</div>
`;
"""

# cURL Examples
CURL_EXAMPLES = """
# Example 1: Admin sends status email by user ID
curl -X POST http://localhost:5000/api/send-will-status-email \\
  -H "Content-Type: application/json" \\
  -b "session_cookie" \\
  -d '{
    "user_id": 5,
    "will_title": "My Last Will",
    "status": "approved",
    "message": "Your will has been officially approved."
  }'

# Example 2: Admin sends email directly to address
curl -X POST http://localhost:5000/api/send-will-status-email \\
  -H "Content-Type: application/json" \\
  -b "session_cookie" \\
  -d '{
    "email": "john@example.com",
    "name": "John Doe",
    "will_title": "John'\''s Will",
    "status": "approved",
    "message": "Your will has been approved."
  }'

# Example 3: User requests status email
curl -X POST http://localhost:5000/api/notify-will-status \\
  -H "Content-Type: application/json" \\
  -b "session_cookie" \\
  -d '{
    "message": "Please confirm receipt"
  }'
"""

# Python Integration Example
PYTHON_INTEGRATION = """
import requests
from typing import Dict, Optional

class WillEmailClient:
    def __init__(self, base_url: str = 'http://localhost:5000'):
        self.base_url = base_url
        self.session = requests.Session()
    
    def send_status_email_by_user_id(
        self,
        user_id: int,
        will_title: str,
        status: str,
        message: str = ''
    ) -> Dict:
        '''Send status email using user ID (admin only)'''
        response = self.session.post(
            f'{self.base_url}/api/send-will-status-email',
            json={
                'user_id': user_id,
                'will_title': will_title,
                'status': status,
                'message': message
            }
        )
        return response.json()
    
    def send_status_email_direct(
        self,
        email: str,
        name: str,
        will_title: str,
        status: str,
        message: str = ''
    ) -> Dict:
        '''Send status email using direct email address (admin only)'''
        response = self.session.post(
            f'{self.base_url}/api/send-will-status-email',
            json={
                'email': email,
                'name': name,
                'will_title': will_title,
                'status': status,
                'message': message
            }
        )
        return response.json()
    
    def request_status_email(self, message: str = '') -> Dict:
        '''Request will status email (user endpoint)'''
        response = self.session.post(
            f'{self.base_url}/api/notify-will-status',
            json={'message': message}
        )
        return response.json()

# Usage:
client = WillEmailClient()

# Admin sends email
result = client.send_status_email_by_user_id(
    user_id=5,
    will_title='My Last Will',
    status='approved',
    message='Your will has been approved.'
)

# User requests email
result = client.request_status_email('Please send my status')
"""

# Response Examples
RESPONSE_EXAMPLES = """
Success Response (200 OK):
{
  "success": true,
  "message": "Will status email sent to user@example.com"
}

Error Response (400 Bad Request):
{
  "error": "Email and name are required"
}

Error Response (401 Unauthorized):
{
  "error": "Unauthorized - Admin access required"
}

Error Response (404 Not Found):
{
  "error": "User not found"
}

Error Response (500 Internal Server Error):
{
  "success": false,
  "error": "Failed to send email: SMTP connection failed"
}
"""

# HTML Form Example for Admin
ADMIN_FORM_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Send Will Status Email</title>
    <style>
        .email-form {
            max-width: 500px;
            margin: 20px auto;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 8px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }
        input, select, textarea {
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-family: Arial, sans-serif;
        }
        button {
            background-color: #2563eb;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #1d4ed8;
        }
    </style>
</head>
<body>
    <div class="email-form">
        <h2>Send Will Status Email</h2>
        <form id="emailForm">
            <div class="form-group">
                <label for="userId">User ID:</label>
                <input type="number" id="userId" required>
            </div>
            
            <div class="form-group">
                <label for="willTitle">Will Title:</label>
                <input type="text" id="willTitle" value="My Last Will and Testament">
            </div>
            
            <div class="form-group">
                <label for="status">Status:</label>
                <select id="status" required>
                    <option value="draft">Draft</option>
                    <option value="submitted">Submitted</option>
                    <option value="pending">Pending</option>
                    <option value="approved">Approved</option>
                    <option value="rejected">Rejected</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="message">Message:</label>
                <textarea id="message" rows="4" placeholder="Optional custom message"></textarea>
            </div>
            
            <button type="button" onclick="sendWillStatusEmail()">Send Email</button>
        </form>
    </div>
    
    <script>
        async function sendWillStatusEmail() {
            const userId = document.getElementById('userId').value;
            const willTitle = document.getElementById('willTitle').value;
            const status = document.getElementById('status').value;
            const message = document.getElementById('message').value;
            
            try {
                const response = await fetch('/api/send-will-status-email', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        user_id: parseInt(userId),
                        will_title: willTitle,
                        status: status,
                        message: message
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    alert('✅ Email sent successfully!');
                } else {
                    alert('❌ Error: ' + result.error);
                }
            } catch (error) {
                alert('❌ Error: ' + error.message);
            }
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    print("API Integration Examples Generated")
    print("\nAvailable examples:")
    print("- ADMIN_SEND_EMAIL_JS")
    print("- USER_REQUEST_STATUS_JS")
    print("- CURL_EXAMPLES")
    print("- PYTHON_INTEGRATION")
    print("- RESPONSE_EXAMPLES")
    print("- ADMIN_FORM_HTML")
