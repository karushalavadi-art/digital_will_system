#!/usr/bin/env python3
"""
Example script demonstrating how to use the will status email functionality.
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
ADMIN_SESSION = {}  # You'll need to have admin logged in

# Example 1: Send status email as admin (using user_id)
def send_status_email_by_user_id(user_id, will_title, status, message):
    """Send will status email using user ID."""
    endpoint = f"{BASE_URL}/api/send-will-status-email"
    
    payload = {
        "user_id": user_id,
        "will_title": will_title,
        "status": status,
        "message": message
    }
    
    print(f"\n📧 Sending email to user {user_id}...")
    print(f"   Title: {will_title}")
    print(f"   Status: {status}")
    print(f"   Message: {message}")
    
    response = requests.post(endpoint, json=payload)
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"   ✅ {result['message']}")
        else:
            print(f"   ❌ {result.get('error', 'Unknown error')}")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
    
    return response.json()


# Example 2: Send status email with direct email address
def send_status_email_direct(email, name, will_title, status, message):
    """Send will status email using email address directly."""
    endpoint = f"{BASE_URL}/api/send-will-status-email"
    
    payload = {
        "email": email,
        "name": name,
        "will_title": will_title,
        "status": status,
        "message": message
    }
    
    print(f"\n📧 Sending email to {email}...")
    print(f"   Name: {name}")
    print(f"   Title: {will_title}")
    print(f"   Status: {status}")
    
    response = requests.post(endpoint, json=payload)
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"   ✅ {result['message']}")
        else:
            print(f"   ❌ {result.get('error', 'Unknown error')}")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
    
    return response.json()


# Example 3: User requests status email
def user_request_status_email(message=""):
    """User requests their will status email."""
    endpoint = f"{BASE_URL}/api/notify-will-status"
    
    payload = {
        "message": message
    } if message else {}
    
    print(f"\n📧 Requesting will status email...")
    if message:
        print(f"   Message: {message}")
    
    response = requests.post(endpoint, json=payload)
    
    if response.status_code == 200:
        result = response.json()
        if result.get('success'):
            print(f"   ✅ {result['message']}")
        else:
            print(f"   ❌ {result.get('error', 'Unknown error')}")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
    
    return response.json()


# Example 4: Send emails for different will statuses
def send_status_updates():
    """Send example status updates for different statuses."""
    
    print("\n" + "="*60)
    print("Will Status Email Examples")
    print("="*60)
    
    # Example: Draft status
    send_status_email_direct(
        email="user1@example.com",
        name="Alice Johnson",
        will_title="My Last Will and Testament",
        status="draft",
        message="Your will is currently in draft mode. You can continue editing."
    )
    
    # Example: Submitted status
    send_status_email_direct(
        email="user2@example.com",
        name="Bob Smith",
        will_title="Bob's Final Will",
        status="submitted",
        message="Your will has been submitted for review."
    )
    
    # Example: Pending status
    send_status_email_direct(
        email="user3@example.com",
        name="Carol White",
        will_title="Testament of Carol",
        status="pending",
        message="Your will is currently being reviewed by our administrators."
    )
    
    # Example: Approved status
    send_status_email_direct(
        email="user4@example.com",
        name="David Brown",
        will_title="David's Will",
        status="approved",
        message="Congratulations! Your will has been officially approved and verified."
    )
    
    # Example: Rejected status
    send_status_email_direct(
        email="user5@example.com",
        name="Emma Davis",
        will_title="Emma's Testament",
        status="rejected",
        message="Your will requires revision. Please review the feedback and resubmit."
    )


if __name__ == "__main__":
    print("Will Status Email Functionality Test")
    print("====================================\n")
    
    print("Note: Make sure:")
    print("  1. The Flask app is running on http://localhost:5000")
    print("  2. You have admin/user session established")
    print("  3. Email configuration is set in environment variables")
    print()
    
    # You can uncomment and run individual examples:
    
    # Example 1: By user ID (requires admin)
    # send_status_email_by_user_id(
    #     user_id=1,
    #     will_title="My Last Will and Testament",
    #     status="approved",
    #     message="Your will has been reviewed and approved."
    # )
    
    # Example 2: Direct email (requires admin)
    # send_status_email_direct(
    #     email="john@example.com",
    #     name="John Doe",
    #     will_title="John's Will",
    #     status="approved",
    #     message="Your will has been approved."
    # )
    
    # Example 3: User requests status
    # user_request_status_email("Please send me my will status")
    
    # Example 4: Send multiple status examples
    # send_status_updates()
    
    print("\n✅ Example functions ready to use!")
    print("\nUncomment examples in the __main__ section to test.")
