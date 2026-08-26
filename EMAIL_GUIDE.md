# Will Status Email Guide

This guide explains how to use the email functionality to send will status notifications to users in the DigiWill system.

## Features

The system includes the following email functions:

### 1. **Approval Email** - `email_approved()`
Sent when a will is approved by an admin.
```python
email_approved(email, name, title, remarks='')
```

### 2. **Rejection Email** - `email_rejected()`
Sent when a will is returned for revision.
```python
email_rejected(email, name, title, remarks='')
```

### 3. **Generic Status Email** - `send_will_status_email()`
Sends a generic status update email for any will status.
```python
send_will_status_email(email, name, title, status, message='')
```

**Supported statuses:**
- `draft` - 💾 Will is in draft mode
- `submitted` - 📤 Will has been submitted
- `pending` - ⏳ Will is pending review
- `approved` - ✓ Will has been approved
- `rejected` - ✗ Will needs revision

## API Endpoints

### 1. Admin: Send Status Email to User
**Endpoint:** `POST /api/send-will-status-email`

**Authentication:** Admin login required (`admin_id` in session)

**Request Body:**
```json
{
  "user_id": 5,
  "email": "user@example.com",
  "name": "John Doe",
  "will_title": "My Last Will and Testament",
  "status": "approved",
  "message": "Your will has been reviewed and approved."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Will status email sent to user@example.com"
}
```

**Note:** You can provide either `user_id` (to lookup from database) or both `email` and `name` directly.

### 2. User: Request Status Email
**Endpoint:** `POST /api/notify-will-status`

**Authentication:** User login required (`user_id` in session)

**Request Body:**
```json
{
  "message": "Please confirm receipt of my will status"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Status email sent successfully"
}
```

This endpoint automatically fetches the user's will information and sends an email with their current status.

## Usage Examples

### Example 1: Admin Sends Status Email Using User ID

```bash
curl -X POST http://localhost:5000/api/send-will-status-email \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 5,
    "will_title": "My Last Will",
    "status": "approved",
    "message": "Congratulations! Your will has been approved."
  }'
```

### Example 2: Admin Sends Status Email With Direct Email

```bash
curl -X POST http://localhost:5000/api/send-will-status-email \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "name": "John Doe",
    "will_title": "My Last Will",
    "status": "approved",
    "message": "Your will has been officially approved."
  }'
```

### Example 3: User Requests Status Email

```bash
curl -X POST http://localhost:5000/api/notify-will-status \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Please send me a status update"
  }'
```

## Email Configuration

The email settings are configured via environment variables. Create a `.env` file in the project root:

```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
MAIL_DEFAULT_SENDER=DigiWill <your_email@gmail.com>
```

### For Gmail:
1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Use the App Password in `MAIL_PASSWORD`

## Email Status Styles

Each status has a unique visual style:

| Status | Icon | Color | Theme |
|--------|------|-------|-------|
| Draft | 💾 | Amber | Work in progress |
| Submitted | 📤 | Blue | Uploaded |
| Pending | ⏳ | Purple | Waiting for review |
| Approved | ✓ | Green | Success |
| Rejected | ✗ | Red | Needs action |

## Testing

To test email functionality:

1. **Run the test script:**
   ```bash
   python test_email.py
   ```

2. **Send a test email via API:**
   ```bash
   curl -X POST http://localhost:5000/api/send-will-status-email \
     -H "Content-Type: application/json" \
     -d '{
       "email": "test@example.com",
       "name": "Test User",
       "will_title": "Test Will",
       "status": "approved",
       "message": "This is a test email"
     }'
   ```

## Troubleshooting

### Email not sending?

1. **Check environment variables:**
   ```bash
   python -c "import os; print(os.environ.get('MAIL_USERNAME'))"
   ```

2. **Run diagnostic test:**
   ```bash
   python test_email.py
   ```

3. **Check Flask-Mail logs:**
   Look at server output for email error messages

### Common Issues:

- **"Failed to send email: [SSL: CERTIFICATE_VERIFY_FAILED]"**
  - May need to use SSL instead of TLS
  - Try: `MAIL_USE_SSL=True` and `MAIL_USE_TLS=False`

- **"Authentication failed"**
  - Check that `MAIL_USERNAME` and `MAIL_PASSWORD` are correct
  - Gmail users need App Passwords, not regular passwords

- **Email received but formatting is broken**
  - Check email client supports HTML emails
  - Some email clients strip CSS styles

## Status Flow

```
Draft → Submitted → Pending → [Approved / Rejected]
                                    ↓
                                  Revision
                                    ↓
                                Resubmit → Pending
```

**Email notifications are sent at:**
1. **Draft** - When user saves
2. **Submitted** - User request
3. **Approved** - Admin approval (automatic)
4. **Rejected** - Admin rejection (automatic)

## Database Schema

Will status fields in database:
- `will.status` - Current state (draft, submitted, pending, approved, rejected)
- `will.approval_status` - Approval state (none, pending, approved, rejected)

## Security Notes

- Admin endpoint requires valid admin session
- User endpoint requires valid user session
- Emails are sent via configured SMTP server
- No sensitive data is stored in email logs
- Rate limiting recommended for production

## Future Enhancements

Potential improvements:
- Scheduled email reminders
- Email templates with personalization
- Recipient notifications (nominees)
- Email delivery tracking
- Bulk email sending to multiple users
- Automatic emails on status changes
