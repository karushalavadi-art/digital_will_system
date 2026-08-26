# Quick Reference: Will Status Email

## Two Ways to Send Will Status Emails

### 1️⃣ **Admin Sends Email** (POST /api/send-will-status-email)
- **Who can use:** Admins only (requires admin login)
- **Purpose:** Send status emails to any user
- **Minimal example:**
```bash
curl -X POST http://localhost:5000/api/send-will-status-email \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 5,
    "status": "approved"
  }'
```

### 2️⃣ **User Requests Email** (POST /api/notify-will-status)
- **Who can use:** Any logged-in user
- **Purpose:** User requests their own will status via email
- **Minimal example:**
```bash
curl -X POST http://localhost:5000/api/notify-will-status \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## Supported Status Types

| Status | Icon | Use Case |
|--------|------|----------|
| `draft` | 💾 | User is still editing |
| `submitted` | 📤 | User submitted for review |
| `pending` | ⏳ | Admin is reviewing |
| `approved` | ✓ | Admin approved the will |
| `rejected` | ✗ | Admin sent for revision |

---

## Admin Endpoint: Full Parameters

```json
{
  "user_id": 5,                    // Required if not using email+name
  "email": "john@example.com",     // Required if not using user_id
  "name": "John Doe",              // Required if not using user_id
  "will_title": "My Last Will",    // Optional (defaults to standard)
  "status": "approved",            // Required
  "message": "Custom message"      // Optional
}
```

**Response on Success:**
```json
{
  "success": true,
  "message": "Will status email sent to john@example.com"
}
```

---

## User Endpoint: Full Parameters

```json
{
  "message": "Optional message"    // Optional
}
```

**Response on Success:**
```json
{
  "success": true,
  "message": "Status email sent successfully"
}
```

---

## JavaScript Integration (Admin Panel)

```javascript
// Simple function for admin to send email
async function sendWillEmail(userId, status, message) {
    const response = await fetch('/api/send-will-status-email', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            user_id: userId,
            status: status,
            message: message
        })
    });
    return await response.json();
}

// Usage:
const result = await sendWillEmail(5, 'approved', 'Your will has been approved');
if (result.success) {
    alert(result.message);
}
```

---

## JavaScript Integration (User Dashboard)

```javascript
// Simple function for user to request status
async function requestWillStatus() {
    const response = await fetch('/api/notify-will-status', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
    });
    return await response.json();
}

// Usage:
const result = await requestWillStatus();
if (result.success) {
    alert('Email sent to your inbox!');
}
```

---

## Setup Checklist

✅ **In app.py:**
- [x] `send_will_status_email()` function added
- [x] `/api/send-will-status-email` endpoint added
- [x] `/api/notify-will-status` endpoint added
- [x] Admin authentication checks
- [x] Error handling

✅ **Configuration:**
- [ ] Set `.env` with email credentials
- [ ] Test email connection: `python test_email.py`
- [ ] Verify SMTP settings are correct

✅ **Frontend Integration (Optional):**
- [ ] Add button in admin panel
- [ ] Add button in user dashboard
- [ ] Use JavaScript functions provided

---

## Email Configuration (.env)

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=DigiWill <your-email@gmail.com>
```

For Gmail: Use an [App Password](https://myaccount.google.com/apppasswords), not your regular password.

---

## Example: Complete Admin Workflow

```javascript
// Admin wants to notify user about will approval

// Step 1: Get user ID (from admin panel)
const userId = 5;

// Step 2: Send email
const response = await fetch('/api/send-will-status-email', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        user_id: userId,
        status: 'approved',
        message: 'Your will has been reviewed and officially approved'
    })
});

// Step 3: Handle response
const result = await response.json();
if (result.success) {
    console.log('✅', result.message); // Email sent successfully
} else {
    console.log('❌ Error:', result.error); // Something went wrong
}
```

---

## Example: Complete User Workflow

```javascript
// User wants to know their will status

// Step 1: Click button (already authenticated)
document.getElementById('statusBtn').addEventListener('click', async () => {
    
    // Step 2: Request status email
    const response = await fetch('/api/notify-will-status', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
    });
    
    // Step 3: Show result
    const result = await response.json();
    if (result.success) {
        alert('✅ Your will status has been emailed to you!');
    } else {
        alert('❌ Error: ' + result.error);
    }
});
```

---

## Common Errors & Solutions

**Error: "Unauthorized - Admin access required"**
- ❌ User is not logged in as admin
- ✅ Log in to admin panel first

**Error: "Email and name are required"**
- ❌ Missing required parameters
- ✅ Provide either `user_id` OR both `email` and `name`

**Error: "User not found"**
- ❌ User ID doesn't exist
- ✅ Use valid user ID from database

**Error: "Failed to send email: SMTP connection failed"**
- ❌ Email configuration wrong
- ✅ Run `python test_email.py` to diagnose
- ✅ Check `.env` file settings

---

## Files Reference

| File | Purpose |
|------|---------|
| **app.py** | Main Flask app with new endpoints |
| **EMAIL_GUIDE.md** | Comprehensive documentation |
| **IMPLEMENTATION_SUMMARY.md** | Full implementation details |
| **email_examples.py** | Python usage examples |
| **API_INTEGRATION_EXAMPLES.py** | JavaScript/cURL examples |

---

## One-Liner Testing

```bash
# Test admin endpoint
python -c "import requests; print(requests.post('http://localhost:5000/api/send-will-status-email', json={'user_id': 1, 'status': 'approved'}).json())"

# Test user endpoint
python -c "import requests; print(requests.post('http://localhost:5000/api/notify-will-status', json={}).json())"
```

---

## Summary

✨ **You now have:**
- 2 new API endpoints for sending emails
- 1 flexible email template function
- Admin-only and user-accessible endpoints
- Full HTML email templates with branding
- Support for 5 different will statuses
- Complete documentation and examples
- Ready-to-use JavaScript integration code

🚀 **Ready to go!** No database changes needed!
