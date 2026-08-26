from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import mysql.connector, os
import random, string

from decimal import Decimal
import json as _builtin_json

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use system environment variables

import sys

if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    static_folder = os.path.join(sys._MEIPASS, 'static')
    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
else:
    app = Flask(__name__)
app.config['SECRET_KEY'] = 'digitalwill_secret_key_2024'

# Flask-Mail Configuration
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USE_SSL'] = os.environ.get('MAIL_USE_SSL', 'False').lower() == 'true'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your_app_password')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', f'DigiWill <{app.config["MAIL_USERNAME"]}>')

mail = Mail(app)

# Custom JSON encoder to handle MySQL Decimal and datetime types
class SafeJSONEncoder(_builtin_json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        if isinstance(obj, datetime):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        return super().default(obj)

def safe_jsonify(data):
    return app.response_class(
        _builtin_json.dumps(data, cls=SafeJSONEncoder),
        mimetype='application/json'
    )

# ─── Phone Number Validation ──────────────────────────────────────────────────
def validate_phone_number(phone):
    """Validates Indian phone numbers: 10 digits or +91 format"""
    if not phone:
        return True  # Phone is optional
    cleaned = ''.join(filter(str.isdigit, phone))
    # Accept 10-digit numbers or 12-digit numbers starting with 91 (for +91)
    return len(cleaned) == 10 or (len(cleaned) == 12 and cleaned.startswith('91'))

def validate_mobile_number(phone):
    """Validates Indian mobile numbers: exactly 10 digits starting with 6-9"""
    if not phone:
        return True  # Phone is optional
    cleaned = ''.join(filter(str.isdigit, phone))
    # Must be exactly 10 digits OR 12 digits starting with 91 (for +91)
    # AND the actual mobile number must start with 6-9
    if len(cleaned) == 10:
        return cleaned[0] in '6789'
    elif len(cleaned) == 12 and cleaned.startswith('91'):
        return cleaned[2] in '6789'
    return False

# ─── MySQL Configuration ──────────────────────────────────────────────────────
# Update these with your MySQL credentials
DB_CONFIG = {
    'host':     'localhost',
    'port':     3306,
    'user':     'root',          # your MySQL username
    'password': '', # your MySQL password
    'database': 'digiwill_db',
    'charset':  'utf8mb4',
    'autocommit': True,          # auto-commit so SELECT queries never hang
    'use_pure':  True,           # use pure Python driver (more stable)
    'connection_timeout': 10
}

# ─── DB Helpers ───────────────────────────────────────────────────────────────
def get_db():
    """Get a MySQL connection with dictionary cursor."""
    config = DB_CONFIG.copy()
    conn = mysql.connector.connect(**config)
    return conn

def get_cursor(conn):
    """Return a buffered dictionary cursor (buffered=True prevents Unread result errors)."""
    return conn.cursor(dictionary=True, buffered=True)

def init_db():
    """Create database and all tables if they don't exist."""
    # First connect without selecting a database to create it
    config = DB_CONFIG.copy()
    db_name = config.pop('database')
    config.pop('autocommit', None)
    config.pop('use_pure', None)
    config.pop('connection_timeout', None)

    conn = mysql.connector.connect(**config)
    cur  = conn.cursor()

    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE `{db_name}`")

    tables = [
        """CREATE TABLE IF NOT EXISTS `user` (
            id            INT AUTO_INCREMENT PRIMARY KEY,
            full_name     VARCHAR(100) NOT NULL,
            email         VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            phone         VARCHAR(20)  DEFAULT '',
            date_of_birth VARCHAR(20)  DEFAULT '',
            address       TEXT,
            created_at    DATETIME     DEFAULT NOW()
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `asset` (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            user_id         INT          NOT NULL,
            asset_name      VARCHAR(100) NOT NULL,
            asset_type      VARCHAR(50)  NOT NULL,
            description     TEXT,
            estimated_value DECIMAL(15,2) DEFAULT 0,
            actual_value    DECIMAL(15,2) DEFAULT 0,
            account_number  VARCHAR(100) DEFAULT '',
            institution     VARCHAR(100) DEFAULT '',
            location        VARCHAR(200) DEFAULT '',
            created_at      DATETIME     DEFAULT NOW(),
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `nominee` (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            user_id         INT         NOT NULL,
            full_name       VARCHAR(100) NOT NULL,
            relationship    VARCHAR(50)  NOT NULL,
            email           VARCHAR(120) DEFAULT '',
            phone           VARCHAR(20)  DEFAULT '',
            date_of_birth   VARCHAR(20)  DEFAULT '',
            address         TEXT,
            id_proof_type   VARCHAR(50)  DEFAULT '',
            id_proof_number VARCHAR(100) DEFAULT '',
            created_at      DATETIME     DEFAULT NOW(),
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `asset_allocation` (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            asset_id    INT          NOT NULL,
            nominee_id  INT          NOT NULL,
            percentage  DECIMAL(5,2) NOT NULL DEFAULT 0,
            notes       TEXT,
            FOREIGN KEY (asset_id)   REFERENCES `asset`(id)   ON DELETE CASCADE,
            FOREIGN KEY (nominee_id) REFERENCES `nominee`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `will` (
            id                   INT AUTO_INCREMENT PRIMARY KEY,
            user_id              INT  NOT NULL UNIQUE,
            title                VARCHAR(200) DEFAULT 'My Last Will and Testament',
            personal_message     TEXT,
            executor_name        VARCHAR(100) DEFAULT '',
            executor_phone       VARCHAR(20)  DEFAULT '',
            executor_email       VARCHAR(120) DEFAULT '',
            executor_address     TEXT,
            executor_contact     VARCHAR(100) DEFAULT '',
            special_instructions TEXT,
            funeral_wishes       TEXT,
            status               VARCHAR(20)  DEFAULT 'draft',
            approval_status      VARCHAR(20)  DEFAULT 'none',
            admin_remarks        TEXT,
            submitted_at         DATETIME     DEFAULT NULL,
            reviewed_at          DATETIME     DEFAULT NULL,
            created_at           DATETIME     DEFAULT NOW(),
            updated_at           DATETIME     DEFAULT NOW(),
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `admin` (
            id            INT AUTO_INCREMENT PRIMARY KEY,
            username      VARCHAR(50)  UNIQUE NOT NULL,
            email         VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at    DATETIME     DEFAULT NOW()
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `notification` (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            user_id    INT         NOT NULL,
            title      VARCHAR(200) NOT NULL,
            message    TEXT         NOT NULL,
            type       VARCHAR(20)  DEFAULT 'info',
            is_read    TINYINT(1)   DEFAULT 0,
            created_at DATETIME     DEFAULT NOW(),
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `will_document` (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            will_id        INT  NOT NULL UNIQUE,
            user_id        INT  NOT NULL,
            snapshot_json  LONGTEXT NOT NULL,
            approved_at    DATETIME DEFAULT NOW(),
            FOREIGN KEY (will_id) REFERENCES `will`(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB""",

        """CREATE TABLE IF NOT EXISTS `password_reset_otp` (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            user_id     INT          NOT NULL,
            email       VARCHAR(120) NOT NULL,
            otp         VARCHAR(6)   NOT NULL,
            attempts    INT          DEFAULT 0,
            is_used     TINYINT(1)   DEFAULT 0,
            created_at  DATETIME     DEFAULT NOW(),
            expires_at  DATETIME     NOT NULL,
            FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE
        ) ENGINE=InnoDB"""
    ]

    for sql in tables:
        cur.execute(sql)

    conn.commit()

    # Add new executor columns to existing will table if they don't exist
    try:
        cur.execute("ALTER TABLE `will` ADD COLUMN executor_phone VARCHAR(20) DEFAULT '' AFTER executor_name")
        conn.commit()
    except: pass
    try:
        cur.execute("ALTER TABLE `will` ADD COLUMN executor_email VARCHAR(120) DEFAULT '' AFTER executor_phone")
        conn.commit()
    except: pass
    try:
        cur.execute("ALTER TABLE `will` ADD COLUMN executor_address TEXT AFTER executor_email")
        conn.commit()
    except: pass

    # Seed default admin
    cur.execute("SELECT id FROM `admin` WHERE username = %s", ('admin',))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO `admin` (username, email, password_hash) VALUES (%s, %s, %s)",
            ('admin', 'admin@digiwill.com', generate_password_hash('admin123'))
        )
        conn.commit()
        print("Default admin created -> username: admin | password: admin123")

    cur.close()
    conn.close()
    print(f"[OK] MySQL database '{db_name}' is ready!")

def row_to_dict(row):   return dict(row) if row else None
def rows_to_list(rows): return [dict(r) for r in (rows or [])]

def fmt_date(s):
    if s is None: return '—'
    try:
        if isinstance(s, datetime): return s.strftime('%d %b %Y')
        s = str(s).strip()
        if not s or s == 'None': return '—'
        return datetime.strptime(s[:19], '%Y-%m-%d %H:%M:%S').strftime('%d %b %Y')
    except: return str(s)[:10]

def fmt_datetime(s):
    if s is None: return '—'
    try:
        if isinstance(s, datetime): return s.strftime('%d %b %Y %H:%M')
        s = str(s).strip()
        if not s or s == 'None': return '—'
        return datetime.strptime(s[:19], '%Y-%m-%d %H:%M:%S').strftime('%d %b %Y %H:%M')
    except: return str(s)

# ─── Email Helpers ────────────────────────────────────────────────────────────
def send_email(to_email, subject, html_body):
    try:
        msg = Message(subject=subject, recipients=[to_email], html=html_body)
        mail.send(msg)
        return True, None
    except Exception as e:
        print(f"Email error: {e}")
        return False, str(e)

def email_approved(email, name, title, remarks=''):
    rem = f"<p style='background:#f0fdf4;border-left:4px solid #16a34a;padding:12px;border-radius:4px;'><strong>Admin Remarks:</strong> {remarks}</p>" if remarks else ""
    html = f"""<div style="font-family:Arial,sans-serif;max-width:580px;margin:0 auto;background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;">
    <div style="background:#1e2a4a;padding:28px;text-align:center;"><div style="font-size:28px;color:#fff;font-weight:700;">DigiWill</div><div style="font-size:13px;color:rgba(255,255,255,0.6);margin-top:4px;">Digital Will & Asset Nominee System</div></div>
    <div style="padding:30px;">
    <div style="text-align:center;margin-bottom:22px;"><div style="width:56px;height:56px;background:#f0fdf4;border:2px solid #bbf7d0;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:24px;color:#16a34a;">✓</div><h2 style="color:#16a34a;margin:12px 0 4px;">Will Approved!</h2><p style="color:#6b7280;font-size:14px;margin:0;">Your will has been officially approved.</p></div>
    <p style="font-size:14px;color:#374151;">Dear <strong>{name}</strong>,</p>
    <p style="font-size:14px;color:#6b7280;line-height:1.7;">Your will titled <strong style="color:#1e2a4a;">"{title}"</strong> has been reviewed and <strong style="color:#16a34a;">officially approved</strong>.</p>
    {rem}
    <div style="text-align:center;margin-top:24px;"><a href="http://localhost:5000/will" style="background:#2563eb;color:#fff;padding:11px 26px;border-radius:8px;text-decoration:none;font-weight:700;font-size:14px;">View My Will →</a></div>
    </div>
    <div style="padding:18px;border-top:1px solid #e5e7eb;text-align:center;font-size:12px;color:#9ca3af;">© 2024 DigiWill · Automated notification</div>
    </div>"""
    return send_email(email, "✓ Your Will Has Been Approved — DigiWill", html)

def email_rejected(email, name, title, remarks=''):
    rem = f"<p style='background:#fef2f2;border-left:4px solid #dc2626;padding:12px;border-radius:4px;color:#b91c1c;'><strong>Reason:</strong> {remarks}</p>" if remarks else ""
    html = f"""<div style="font-family:Arial,sans-serif;max-width:580px;margin:0 auto;background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;">
    <div style="background:#1e2a4a;padding:28px;text-align:center;"><div style="font-size:28px;color:#fff;font-weight:700;">DigiWill</div><div style="font-size:13px;color:rgba(255,255,255,0.6);margin-top:4px;">Digital Will & Asset Nominee System</div></div>
    <div style="padding:30px;">
    <div style="text-align:center;margin-bottom:22px;"><div style="width:56px;height:56px;background:#fef2f2;border:2px solid #fecaca;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:24px;color:#dc2626;">✗</div><h2 style="color:#dc2626;margin:12px 0 4px;">Will Needs Revision</h2></div>
    <p style="font-size:14px;color:#374151;">Dear <strong>{name}</strong>,</p>
    <p style="font-size:14px;color:#6b7280;line-height:1.7;">Your will titled <strong>"{title}"</strong> has been <strong style="color:#dc2626;">returned for revision</strong>.</p>
    {rem}
    <p style="font-size:14px;color:#6b7280;">Please log in, update your will, and resubmit.</p>
    <div style="text-align:center;margin-top:24px;"><a href="http://localhost:5000/will" style="background:#2563eb;color:#fff;padding:11px 26px;border-radius:8px;text-decoration:none;font-weight:700;font-size:14px;">Update My Will →</a></div>
    </div>
    <div style="padding:18px;border-top:1px solid #e5e7eb;text-align:center;font-size:12px;color:#9ca3af;">© 2024 DigiWill · Automated notification</div>
    </div>"""
    return send_email(email, "⚠ Your Will Needs Revision — DigiWill", html)

def send_will_status_email(email, name, title, status, message=''):
    """Send a generic will status update email to user."""
    status_icons = {
        'draft': ('💾', '#f59e0b', '#78350f'),
        'submitted': ('📤', '#3b82f6', '#172554'),
        'pending': ('⏳', '#8b5cf6', '#3f0f5c'),
        'approved': ('✓', '#16a34a', '#052e16'),
        'rejected': ('✗', '#dc2626', '#7f1d1d'),
    }
    
    icon, color, bg = status_icons.get(status, ('•', '#6b7280', '#1f2937'))
    message_html = f"<p style='font-size:14px;color:#6b7280;'>{message}</p>" if message else ""
    
    status_display = status.capitalize()
    html = f"""<div style="font-family:Arial,sans-serif;max-width:580px;margin:0 auto;background:#fff;border:1px solid #e5e7eb;border-radius:10px;overflow:hidden;">
    <div style="background:#1e2a4a;padding:28px;text-align:center;"><div style="font-size:28px;color:#fff;font-weight:700;">DigiWill</div><div style="font-size:13px;color:rgba(255,255,255,0.6);margin-top:4px;">Digital Will & Asset Nominee System</div></div>
    <div style="padding:30px;">
    <div style="text-align:center;margin-bottom:22px;"><div style="width:56px;height:56px;background:{bg};border:2px solid {color};border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:24px;color:{color};">{icon}</div><h2 style="color:{color};margin:12px 0 4px;">Will Status: {status_display}</h2></div>
    <p style="font-size:14px;color:#374151;">Dear <strong>{name}</strong>,</p>
    <p style="font-size:14px;color:#6b7280;line-height:1.7;">Your will titled <strong>"{title}"</strong> status has been updated to <strong style="color:{color};">{status_display}</strong>.</p>
    {message_html}
    <div style="text-align:center;margin-top:24px;"><a href="http://localhost:5000/will" style="background:#2563eb;color:#fff;padding:11px 26px;border-radius:8px;text-decoration:none;font-weight:700;font-size:14px;">View My Will →</a></div>
    </div>
    <div style="padding:18px;border-top:1px solid #e5e7eb;text-align:center;font-size:12px;color:#9ca3af;">© 2024 DigiWill · Automated notification</div>
    </div>"""
    return send_email(email, f"📋 Your Will Status Updated — DigiWill", html)

def add_notif(conn, user_id, title, message, ntype='info'):
    cur = get_cursor(conn)
    cur.execute('INSERT INTO `notification` (user_id, title, message, type) VALUES (%s, %s, %s, %s)',
                (user_id, title, message, ntype))
    cur.close()

# ─── Auth Routes ──────────────────────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session: return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'GET': return render_template('register.html')
    data = request.get_json()
    
    # Validate phone number if provided
    phone = data.get('phone', '').strip()
    if phone and not validate_phone_number(phone):
        return jsonify({'success': False, 'message': 'Invalid phone number. Please enter a valid 10-digit phone number.'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `user` WHERE email = %s', (data['email'],))
        if cur.fetchone():
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        cur.execute(
            'INSERT INTO `user` (full_name, email, password_hash, phone, date_of_birth, address) VALUES (%s,%s,%s,%s,%s,%s)',
            (data['full_name'], data['email'], generate_password_hash(data['password']),
             phone, data.get('date_of_birth',''), data.get('address',''))
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Account created successfully'})
    finally: cur.close(); conn.close()

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'GET': return render_template('login.html')
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `user` WHERE email = %s', (data['email'],))
        user = cur.fetchone()
        if user and check_password_hash(user['password_hash'], data['password']):
            session['user_id']   = user['id']
            session['user_name'] = user['full_name']
            return jsonify({'success': True, 'redirect': '/dashboard'})
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
    finally: cur.close(); conn.close()

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('index'))

# ─── Password Reset / Forgot Password ──────────────────────────────────────────
def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(email, otp, full_name=''):
    """Send OTP via email"""
    try:
        msg = Message(
            subject='DigiWill - Password Reset OTP',
            recipients=[email],
            html=f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; text-align: center; color: white; border-radius: 8px 8px 0 0;">
                    <h2 style="margin: 0;">DigiWill</h2>
                    <p style="margin: 5px 0 0 0; font-size: 14px;">Password Reset Request</p>
                </div>
                <div style="background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px;">
                    <p>Hello {full_name or 'User'},</p>
                    <p>We received a request to reset your DigiWill account password. Use the OTP below to proceed:</p>
                    <div style="background: white; border: 2px solid #667eea; padding: 20px; text-align: center; margin: 20px 0; border-radius: 8px;">
                        <h3 style="color: #667eea; letter-spacing: 5px; margin: 0; font-size: 32px;">{otp}</h3>
                    </div>
                    <p style="color: #666; font-size: 14px;">This OTP is valid for 10 minutes only. Do not share this code with anyone.</p>
                    <p style="color: #999; font-size: 12px;">If you didn't request this, please ignore this email. Your account is secure.</p>
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    <p style="color: #999; font-size: 12px; text-align: center;">© 2024 DigiWill. All rights reserved.</p>
                </div>
            </div>
            """
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending OTP email: {e}")
        return False

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Step 1: User enters email to initiate password reset"""
    if request.method == 'GET':
        return render_template('forgot_password.html')
    
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        # Check if user exists with this email
        cur.execute('SELECT id, full_name FROM `user` WHERE email = %s', (email,))
        user = cur.fetchone()
        
        if not user:
            # Security: Don't reveal if email exists or not
            return jsonify({'success': True, 'message': 'If this email exists, you will receive an OTP'}), 200
        
        # Generate OTP
        otp = generate_otp()
        expires_at = datetime.now() + timedelta(minutes=10)
        
        # Clear any previous unused OTPs for this user
        cur.execute('DELETE FROM `password_reset_otp` WHERE user_id = %s AND is_used = 0', (user['id'],))
        
        # Store OTP in database
        cur.execute('''
            INSERT INTO `password_reset_otp` (user_id, email, otp, expires_at)
            VALUES (%s, %s, %s, %s)
        ''', (user['id'], email, otp, expires_at))
        conn.commit()
        
        # Send OTP email
        email_sent = send_otp_email(email, otp, user['full_name'])
        
        if email_sent:
            return jsonify({'success': True, 'message': 'OTP sent to your email', 'email': email}), 200
        else:
            return jsonify({'success': False, 'message': 'Failed to send OTP. Please try again'}), 500
    
    except Exception as e:
        print(f"Error in forgot_password: {e}")
        return jsonify({'success': False, 'message': 'An error occurred'}), 500
    finally:
        cur.close(); conn.close()

@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    """Step 2: User verifies OTP"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    otp = data.get('otp', '').strip()
    
    if not email or not otp:
        return jsonify({'success': False, 'message': 'Email and OTP are required'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        # Get OTP record
        cur.execute('''
            SELECT id, user_id, otp, attempts, expires_at, is_used 
            FROM `password_reset_otp` 
            WHERE email = %s AND is_used = 0
            ORDER BY created_at DESC LIMIT 1
        ''', (email,))
        otp_record = cur.fetchone()
        
        if not otp_record:
            return jsonify({'success': False, 'message': 'No OTP found. Request a new one'}), 400
        
        # Check if OTP is expired
        if datetime.now() > otp_record['expires_at']:
            return jsonify({'success': False, 'message': 'OTP has expired. Request a new one'}), 400
        
        # Check if too many attempts
        if otp_record['attempts'] >= 3:
            return jsonify({'success': False, 'message': 'Too many failed attempts. Request a new OTP'}), 400
        
        # Verify OTP
        if otp != otp_record['otp']:
            # Increment attempts
            cur.execute('UPDATE `password_reset_otp` SET attempts = attempts + 1 WHERE id = %s', (otp_record['id'],))
            conn.commit()
            remaining_attempts = 3 - (otp_record['attempts'] + 1)
            return jsonify({'success': False, 'message': f'Invalid OTP. {remaining_attempts} attempts remaining'}), 400
        
        # Mark OTP as used
        cur.execute('UPDATE `password_reset_otp` SET is_used = 1 WHERE id = %s', (otp_record['id'],))
        conn.commit()
        
        return jsonify({'success': True, 'message': 'OTP verified successfully', 'user_id': otp_record['user_id']}), 200
    
    except Exception as e:
        print(f"Error in verify_otp: {e}")
        return jsonify({'success': False, 'message': 'An error occurred'}), 500
    finally:
        cur.close(); conn.close()

@app.route('/reset-password', methods=['POST'])
def reset_password():
    """Step 3: User sets new password after OTP verification"""
    data = request.get_json()
    user_id = data.get('user_id')
    new_password = data.get('new_password', '').strip()
    confirm_password = data.get('confirm_password', '').strip()
    
    if not user_id or not new_password or not confirm_password:
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    if new_password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
    
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        # Update user password
        password_hash = generate_password_hash(new_password)
        cur.execute('UPDATE `user` SET password_hash = %s WHERE id = %s', (password_hash, user_id))
        conn.commit()
        
        return jsonify({'success': True, 'message': 'Password reset successfully', 'redirect': '/login'}), 200
    
    except Exception as e:
        print(f"Error in reset_password: {e}")
        return jsonify({'success': False, 'message': 'Failed to reset password'}), 500
    finally:
        cur.close(); conn.close()

# ─── Admin Auth ───────────────────────────────────────────────────────────────
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'GET':
        if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
        return render_template('admin_login.html')
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `admin` WHERE username = %s', (data['username'],))
        admin = cur.fetchone()
        if admin and check_password_hash(admin['password_hash'], data['password']):
            session['admin_id']       = admin['id']
            session['admin_username'] = admin['username']
            return jsonify({'success': True, 'redirect': '/admin/dashboard'})
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    finally: cur.close(); conn.close()

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None); session.pop('admin_username', None)
    return redirect(url_for('admin_login'))

def admin_required(): return 'admin_id' not in session

@app.route('/admin/dashboard')
def admin_dashboard():
    if admin_required(): return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

# ─── Admin API ────────────────────────────────────────────────────────────────
@app.route('/api/admin/stats')
def admin_stats():
    if admin_required(): return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT COUNT(*) AS c FROM `user`');           total_users  = cur.fetchone()['c']
        cur.execute('SELECT COUNT(*) AS c FROM `will`');           total_wills  = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) AS c FROM `will` WHERE approval_status='pending' AND status='finalized'"); pending = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) AS c FROM `will` WHERE approval_status='approved'"); approved = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) AS c FROM `will` WHERE approval_status='rejected'"); rejected = cur.fetchone()['c']
        cur.execute('SELECT COUNT(*) AS c FROM `asset`');          total_assets = cur.fetchone()['c']
        cur.execute('''SELECT w.*, u.full_name, u.email FROM `will` w
                       JOIN `user` u ON u.id = w.user_id
                       ORDER BY w.updated_at DESC LIMIT 5''')
        recent = rows_to_list(cur.fetchall())
        for w in recent:
            w['updated_at']   = fmt_datetime(w.get('updated_at'))
            w['submitted_at'] = fmt_datetime(w.get('submitted_at'))
        return jsonify({'total_users': total_users, 'total_wills': total_wills,
                        'pending': pending, 'approved': approved, 'rejected': rejected,
                        'total_assets': total_assets, 'recent_wills': recent})
    finally: cur.close(); conn.close()

@app.route('/api/admin/wills')
def admin_get_wills():
    if admin_required(): return jsonify({'error': 'Unauthorized'}), 401
    sf = request.args.get('status', 'all')
    conn = get_db(); cur = get_cursor(conn)
    try:
        q = '''SELECT w.*, u.full_name, u.email, u.phone,
               (SELECT COUNT(*) FROM `asset` WHERE user_id=u.id) AS asset_count,
               (SELECT COUNT(*) FROM `nominee` WHERE user_id=u.id) AS nominee_count
               FROM `will` w JOIN `user` u ON u.id = w.user_id '''
        if sf == 'pending':
            q += "WHERE w.approval_status='pending' AND w.status='finalized' "
        elif sf in ('approved', 'rejected'):
            q += f"WHERE w.approval_status='{sf}' "
        q += 'ORDER BY w.updated_at DESC'
        cur.execute(q)
        wills = rows_to_list(cur.fetchall())
        for w in wills:
            w['updated_at']   = fmt_datetime(w.get('updated_at'))
            w['submitted_at'] = fmt_datetime(w.get('submitted_at'))
            w['reviewed_at']  = fmt_datetime(w.get('reviewed_at'))
            w['created_at']   = fmt_date(w.get('created_at'))
        return jsonify(wills)
    finally: cur.close(); conn.close()

@app.route('/api/admin/will/<int:will_id>')
def admin_get_will_detail(will_id):
    if admin_required(): return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('''SELECT w.*, u.full_name, u.email, u.phone, u.address, u.date_of_birth
                       FROM `will` w JOIN `user` u ON u.id = w.user_id WHERE w.id = %s''', (will_id,))
        will = row_to_dict(cur.fetchone())
        if not will: return jsonify({'error': 'Not found'}), 404
        uid = will['user_id']
        cur.execute('SELECT * FROM `asset` WHERE user_id = %s', (uid,))
        assets = rows_to_list(cur.fetchall())
        for a in assets:
            cur.execute('''SELECT aa.*, n.full_name AS nominee_name, n.relationship
                           FROM `asset_allocation` aa
                           JOIN `nominee` n ON n.id = aa.nominee_id
                           WHERE aa.asset_id = %s''', (a['id'],))
            a['allocations'] = rows_to_list(cur.fetchall())
        cur.execute('SELECT * FROM `nominee` WHERE user_id = %s', (uid,))
        nominees = rows_to_list(cur.fetchall())
        will['updated_at']   = fmt_datetime(will.get('updated_at'))
        will['submitted_at'] = fmt_datetime(will.get('submitted_at'))
        will['reviewed_at']  = fmt_datetime(will.get('reviewed_at'))
        return jsonify({'will': will, 'assets': assets, 'nominees': nominees})
    finally: cur.close(); conn.close()

@app.route('/api/admin/will/<int:will_id>/review', methods=['POST'])
def admin_review_will(will_id):
    if admin_required(): return jsonify({'error': 'Unauthorized'}), 401
    data    = request.get_json()
    action  = data.get('action')
    remarks = data.get('remarks', '').strip()
    if action not in ('approve', 'reject'): return jsonify({'error': 'Invalid action'}), 400
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('''SELECT w.*, u.full_name, u.email, u.phone, u.address
                       FROM `will` w JOIN `user` u ON u.id = w.user_id WHERE w.id = %s''', (will_id,))
        will = row_to_dict(cur.fetchone())
        if not will: return jsonify({'error': 'Not found'}), 404
        now        = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        new_status = 'approved' if action == 'approve' else 'rejected'
        cur.execute('UPDATE `will` SET approval_status=%s, admin_remarks=%s, reviewed_at=%s WHERE id=%s',
                    (new_status, remarks, now, will_id))

        if action == 'approve':
            # ── Snapshot: collect assets + nominees + allocations ──
            uid = will['user_id']
            cur.execute('SELECT * FROM `asset` WHERE user_id=%s', (uid,))
            assets = rows_to_list(cur.fetchall())
            for a in assets:
                cur.execute('''SELECT aa.percentage, aa.notes, n.full_name AS nominee_name,
                               n.relationship, n.email AS nominee_email, n.phone AS nominee_phone
                               FROM `asset_allocation` aa
                               JOIN `nominee` n ON n.id = aa.nominee_id
                               WHERE aa.asset_id = %s''', (a['id'],))
                a['allocations'] = rows_to_list(cur.fetchall())
                a['estimated_value'] = float(a.get('estimated_value') or 0)
            cur.execute('SELECT * FROM `nominee` WHERE user_id=%s', (uid,))
            nominees = rows_to_list(cur.fetchall())

            import json as _json
            snapshot = {
                'will_title':    will['title'],
                'testator':      {'name': will['full_name'], 'email': will['email'],
                                  'phone': will.get('phone',''), 'address': will.get('address','')},
                'personal_message':     will.get('personal_message',''),
                'executor_name':        will.get('executor_name',''),
                'executor_phone':       will.get('executor_phone',''),
                'executor_email':       will.get('executor_email',''),
                'executor_address':     will.get('executor_address',''),
                'executor_contact':     will.get('executor_contact',''),
                'special_instructions': will.get('special_instructions',''),
                'funeral_wishes':       will.get('funeral_wishes',''),
                'admin_remarks':        remarks,
                'approved_at':          now,
                'assets':   assets,
                'nominees': nominees,
            }
            snapshot_json = _json.dumps(snapshot, default=str)

            # Insert or replace snapshot
            cur.execute('SELECT id FROM `will_document` WHERE will_id=%s', (will_id,))
            if cur.fetchone():
                cur.execute('UPDATE `will_document` SET snapshot_json=%s, approved_at=%s WHERE will_id=%s',
                            (snapshot_json, now, will_id))
            else:
                cur.execute('INSERT INTO `will_document` (will_id, user_id, snapshot_json, approved_at) VALUES (%s,%s,%s,%s)',
                            (will_id, uid, snapshot_json, now))

            add_notif(conn, will['user_id'], '✓ Will Approved',
                      f'Your will "{will["title"]}" has been approved. You can now download the official copy.' +
                      (' Remarks: ' + remarks if remarks else ''), 'success')
        else:
            add_notif(conn, will['user_id'], '⚠ Will Needs Revision',
                      f'Your will "{will["title"]}" was returned for revision.' +
                      (' Reason: ' + remarks if remarks else ''), 'error')

        conn.commit()
        ok, err = email_approved(will['email'], will['full_name'], will['title'], remarks) \
                 if action == 'approve' else \
                 email_rejected(will['email'], will['full_name'], will['title'], remarks)
        if not ok:
            print(f"Warning: failed to send review email for will {will_id}: {err}")
        return jsonify({'success': True, 'message': f'Will {new_status} successfully.', 'email_sent': ok, 'email_error': err})
    finally: cur.close(); conn.close()


@app.route('/api/will/document')
def get_will_document():
    """Returns the approved will snapshot for the logged-in user."""
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('''SELECT wd.snapshot_json, wd.approved_at
                       FROM `will_document` wd
                       JOIN `will` w ON w.id = wd.will_id
                       WHERE w.user_id = %s''', (session['user_id'],))
        row = row_to_dict(cur.fetchone())
        if not row: return jsonify({'error': 'No approved will document found'}), 404
        import json as _json
        snapshot = _json.loads(row['snapshot_json'])
        snapshot['approved_at'] = fmt_datetime(row['approved_at'])
        return jsonify(snapshot)
    finally: cur.close(); conn.close()

@app.route('/api/admin/users')
def admin_get_users():
    if admin_required(): return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('''SELECT u.*,
                       (SELECT COUNT(*) FROM `asset`   WHERE user_id=u.id) AS asset_count,
                       (SELECT COUNT(*) FROM `nominee` WHERE user_id=u.id) AS nominee_count,
                       (SELECT approval_status FROM `will` WHERE user_id=u.id) AS will_status
                       FROM `user` u ORDER BY u.created_at DESC''')
        users = rows_to_list(cur.fetchall())
        for u in users:
            u.pop('password_hash', None)
            u['created_at'] = fmt_date(u.get('created_at'))
        return jsonify(users)
    finally: cur.close(); conn.close()

# ─── User Dashboard ───────────────────────────────────────────────────────────
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/api/dashboard-stats')
def dashboard_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    uid = int(session['user_id'])

    try:
        conn = get_db()
        cur  = conn.cursor(dictionary=True, buffered=True)

        # ── User ──────────────────────────────────────────
        cur.execute("SELECT full_name, email, phone, created_at FROM user WHERE id = %s", (uid,))
        user = cur.fetchone()
        if not user:
            cur.close(); conn.close()
            return jsonify({'error': 'User not found'}), 404

        user_name  = str(user['full_name'] or '')
        user_email = str(user['email'] or '')
        user_since = fmt_date(user['created_at'])

        # ── Assets ────────────────────────────────────────
        cur.execute("SELECT asset_name, asset_type, estimated_value FROM asset WHERE user_id = %s ORDER BY id DESC", (uid,))
        asset_rows = cur.fetchall()

        total_assets = len(asset_rows)
        total_value  = 0.0
        breakdown    = {}
        recent       = []

        for a in asset_rows:
            val   = float(a['estimated_value'] or 0)
            atype = str(a['asset_type'] or 'other')
            total_value += val
            breakdown[atype] = round(breakdown.get(atype, 0.0) + val, 2)
            if len(recent) < 5:
                recent.append({
                    'name':  str(a['asset_name'] or ''),
                    'type':  atype,
                    'value': round(val, 2)
                })

        # ── Nominees ──────────────────────────────────────
        cur.execute("SELECT id, full_name, relationship FROM nominee WHERE user_id = %s ORDER BY id DESC", (uid,))
        nom_rows = cur.fetchall()
        total_nominees = len(nom_rows)

        nominee_summary = []
        for n in nom_rows[:6]:
            cur.execute("SELECT COUNT(*) AS c, COALESCE(SUM(percentage),0) AS tp FROM asset_allocation WHERE nominee_id = %s", (int(n['id']),))
            info = cur.fetchone()
            nominee_summary.append({
                'name':         str(n['full_name'] or ''),
                'relationship': str(n['relationship'] or ''),
                'assets':       int(info['c'] or 0),
                'total_pct':    round(float(info['tp'] or 0), 1)
            })

        # ── Will ──────────────────────────────────────────
        cur.execute("SELECT title, status, approval_status, admin_remarks, executor_name, personal_message, submitted_at, reviewed_at, updated_at FROM will WHERE user_id = %s", (uid,))
        will_row = cur.fetchone()

        cur.close()
        conn.close()

        will_status   = 'not_created'
        will_approval = 'none'
        will_info     = None

        if will_row:
            will_status   = str(will_row['status'] or 'draft')
            will_approval = str(will_row['approval_status'] or 'none')
            will_info = {
                'title':            str(will_row['title'] or 'My Last Will and Testament'),
                'status':           will_status,
                'approval_status':  will_approval,
                'admin_remarks':    str(will_row['admin_remarks'] or ''),
                'executor_name':    str(will_row['executor_name'] or ''),
                'personal_message': str(will_row['personal_message'] or ''),
                'submitted_at':     fmt_datetime(will_row['submitted_at']),
                'reviewed_at':      fmt_datetime(will_row['reviewed_at']),
                'updated_at':       fmt_datetime(will_row['updated_at']),
            }

        # ── Build response ─────────────────────────────────
        data = {
            'user': {
                'name':       user_name,
                'email':      user_email,
                'created_at': user_since
            },
            'total_assets':    total_assets,
            'total_nominees':  total_nominees,
            'total_value':     round(total_value, 2),
            'will_status':     will_status,
            'will_approval':   will_approval,
            'asset_breakdown': breakdown,
            'recent_assets':   recent,
            'nominee_summary': nominee_summary,
            'will_info':       will_info
        }

        return safe_jsonify(data)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ─── Assets ───────────────────────────────────────────────────────────────────
@app.route('/assets')
def assets_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('assets.html')

@app.route('/api/assets', methods=['GET'])
def get_assets():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `asset` WHERE user_id = %s ORDER BY id DESC', (session['user_id'],))
        assets = rows_to_list(cur.fetchall())
        for a in assets:
            cur.execute('SELECT * FROM `asset_allocation` WHERE asset_id = %s', (a['id'],))
            a['allocations']     = rows_to_list(cur.fetchall())
            a['created_at']      = fmt_date(a.get('created_at'))
            a['estimated_value'] = float(a.get('estimated_value') or 0)
        return jsonify(assets)
    finally: cur.close(); conn.close()

@app.route('/api/assets', methods=['POST'])
def add_asset():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute(
            'INSERT INTO `asset` (user_id,asset_name,asset_type,description,estimated_value,actual_value,account_number,institution,location) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (session['user_id'], data['asset_name'], data['asset_type'], data.get('description',''),
             float(data.get('estimated_value', 0)), float(data.get('actual_value', 0)), data.get('account_number',''),
             data.get('institution',''), data.get('location',''))
        )
        conn.commit()
        return jsonify({'success': True, 'id': cur.lastrowid, 'message': 'Asset added successfully'})
    finally: cur.close(); conn.close()

@app.route('/api/assets/<int:asset_id>', methods=['PUT'])
def update_asset(asset_id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `asset` WHERE id=%s AND user_id=%s', (asset_id, session['user_id']))
        if not cur.fetchone(): return jsonify({'error': 'Not found'}), 404
        cur.execute(
            'UPDATE `asset` SET asset_name=%s,asset_type=%s,description=%s,estimated_value=%s,actual_value=%s,account_number=%s,institution=%s,location=%s WHERE id=%s',
            (data.get('asset_name'), data.get('asset_type'), data.get('description',''),
             float(data.get('estimated_value', 0)), float(data.get('actual_value', 0)), data.get('account_number',''),
             data.get('institution',''), data.get('location',''), asset_id)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Asset updated'})
    finally: cur.close(); conn.close()

@app.route('/api/assets/<int:asset_id>', methods=['DELETE'])
def delete_asset(asset_id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `asset` WHERE id=%s AND user_id=%s', (asset_id, session['user_id']))
        if not cur.fetchone(): return jsonify({'error': 'Not found'}), 404
        cur.execute('DELETE FROM `asset_allocation` WHERE asset_id=%s', (asset_id,))
        cur.execute('DELETE FROM `asset` WHERE id=%s', (asset_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Asset deleted'})
    finally: cur.close(); conn.close()

# ─── Nominees ─────────────────────────────────────────────────────────────────
@app.route('/nominees')
def nominees_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('nominees.html')

@app.route('/api/nominees', methods=['GET'])
def get_nominees():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `nominee` WHERE user_id=%s ORDER BY id DESC', (session['user_id'],))
        nominees = rows_to_list(cur.fetchall())
        for n in nominees:
            cur.execute('SELECT percentage FROM `asset_allocation` WHERE nominee_id=%s', (n['id'],))
            allocs = cur.fetchall()
            n['assets_assigned']  = len(allocs)
            n['total_allocation'] = sum(float(a['percentage']) for a in allocs)
            n['created_at']       = fmt_date(n.get('created_at'))
        return jsonify(nominees)
    finally: cur.close(); conn.close()

@app.route('/api/nominees', methods=['POST'])
def add_nominee():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    
    # Validate phone number if provided
    phone = data.get('phone', '').strip()
    if phone and not validate_phone_number(phone):
        return jsonify({'error': 'Invalid phone number. Please enter a valid 10-digit phone number.'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute(
            'INSERT INTO `nominee` (user_id,full_name,relationship,email,phone,date_of_birth,address,id_proof_type,id_proof_number) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (session['user_id'], data['full_name'], data['relationship'],
             data.get('email',''), phone, data.get('date_of_birth',''),
             data.get('address',''), data.get('id_proof_type',''), data.get('id_proof_number',''))
        )
        conn.commit()
        return jsonify({'success': True, 'id': cur.lastrowid, 'message': 'Nominee added successfully'})
    finally: cur.close(); conn.close()

@app.route('/api/nominees/<int:nominee_id>', methods=['PUT'])
def update_nominee(nominee_id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    
    # Validate phone number if provided
    phone = data.get('phone', '').strip()
    if phone and not validate_phone_number(phone):
        return jsonify({'error': 'Invalid phone number. Please enter a valid 10-digit phone number.'}), 400
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `nominee` WHERE id=%s AND user_id=%s', (nominee_id, session['user_id']))
        if not cur.fetchone(): return jsonify({'error': 'Not found'}), 404
        cur.execute(
            'UPDATE `nominee` SET full_name=%s,relationship=%s,email=%s,phone=%s,date_of_birth=%s,address=%s,id_proof_type=%s,id_proof_number=%s WHERE id=%s',
            (data.get('full_name'), data.get('relationship'), data.get('email',''),
             phone, data.get('date_of_birth',''), data.get('address',''),
             data.get('id_proof_type',''), data.get('id_proof_number',''), nominee_id)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Nominee updated'})
    finally: cur.close(); conn.close()

@app.route('/api/nominees/<int:nominee_id>', methods=['DELETE'])
def delete_nominee(nominee_id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `nominee` WHERE id=%s AND user_id=%s', (nominee_id, session['user_id']))
        if not cur.fetchone(): return jsonify({'error': 'Not found'}), 404
        cur.execute('DELETE FROM `asset_allocation` WHERE nominee_id=%s', (nominee_id,))
        cur.execute('DELETE FROM `nominee` WHERE id=%s', (nominee_id,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Nominee deleted'})
    finally: cur.close(); conn.close()

# ─── Allocations ──────────────────────────────────────────────────────────────
@app.route('/allocations')
def allocations_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('allocations.html')

@app.route('/api/allocations', methods=['POST'])
def save_allocations():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data     = request.get_json()
    asset_id = data['asset_id']
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT id FROM `asset` WHERE id=%s AND user_id=%s', (asset_id, session['user_id']))
        if not cur.fetchone(): return jsonify({'error': 'Asset not found'}), 404
        total = sum(float(a['percentage']) for a in data['allocations'])
        if total > 100: return jsonify({'success': False, 'message': 'Total cannot exceed 100%'}), 400
        cur.execute('DELETE FROM `asset_allocation` WHERE asset_id=%s', (asset_id,))
        for alloc in data['allocations']:
            if float(alloc['percentage']) > 0:
                cur.execute('INSERT INTO `asset_allocation` (asset_id,nominee_id,percentage,notes) VALUES (%s,%s,%s,%s)',
                            (asset_id, int(alloc['nominee_id']), float(alloc['percentage']), alloc.get('notes','')))
        conn.commit()
        return jsonify({'success': True, 'message': 'Allocations saved successfully'})
    finally: cur.close(); conn.close()

@app.route('/api/allocations/summary')
def allocation_summary():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    uid = session['user_id']
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `asset` WHERE user_id=%s', (uid,))
        assets = rows_to_list(cur.fetchall())
        cur.execute('SELECT * FROM `nominee` WHERE user_id=%s', (uid,))
        nominees = rows_to_list(cur.fetchall())
        summary = []
        for asset in assets:
            cur.execute('SELECT * FROM `asset_allocation` WHERE asset_id=%s', (asset['id'],))
            allocs    = rows_to_list(cur.fetchall())
            allocated = sum(float(a['percentage']) for a in allocs)
            nom_allocs = []
            for alloc in allocs:
                cur.execute('SELECT * FROM `nominee` WHERE id=%s', (alloc['nominee_id'],))
                nom = row_to_dict(cur.fetchone())
                if nom:
                    nom_allocs.append({'nominee_name': nom['full_name'], 'relationship': nom['relationship'],
                                       'percentage': float(alloc['percentage']), 'notes': alloc.get('notes','')})
            summary.append({
                'asset_id': asset['id'], 'asset_name': asset['asset_name'],
                'asset_type': asset['asset_type'],
                'estimated_value': float(asset.get('estimated_value') or 0),
                'allocated_percent': allocated, 'unallocated_percent': 100 - allocated,
                'nominees': nom_allocs
            })
        return jsonify({'assets': summary,
                        'nominees': [{'id': n['id'], 'name': n['full_name'], 'relationship': n['relationship']} for n in nominees]})
    finally: cur.close(); conn.close()

# ─── Will ─────────────────────────────────────────────────────────────────────
@app.route('/will')
def will_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('will.html')

@app.route('/api/will', methods=['GET'])
def get_will():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `will` WHERE user_id=%s', (session['user_id'],))
        will = row_to_dict(cur.fetchone())
        if not will: return jsonify(None)
        will['created_at']   = fmt_date(will.get('created_at'))
        will['updated_at']   = fmt_datetime(will.get('updated_at'))
        will['submitted_at'] = fmt_datetime(will.get('submitted_at'))
        will['reviewed_at']  = fmt_datetime(will.get('reviewed_at'))
        return jsonify(will)
    finally: cur.close(); conn.close()

@app.route('/api/will', methods=['POST'])
def save_will():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        now    = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        status = data.get('status', 'draft')
        
        # Validate executor phone number if provided
        executor_phone = data.get('executor_phone', '').strip()
        if executor_phone and not validate_mobile_number(executor_phone):
            return jsonify({'error': 'Invalid executor mobile number. Please enter a valid 10-digit mobile number starting with 6-9.'}), 400
        
        cur.execute('SELECT id, approval_status, status FROM `will` WHERE user_id=%s', (session['user_id'],))
        existing = cur.fetchone()
        
        if existing:
            # Check if will is already finalized (submitted) - prevent editing
            if existing['status'] == 'finalized':
                # Only allow submission status change if trying to finalize again, otherwise reject
                if status != 'finalized':
                    return jsonify({'error': 'Will is submitted and read-only. Delete and rewrite to make changes.'}), 403
            
            if status == 'finalized':
                # User is submitting the will for review
                cur.execute(
                    'UPDATE `will` SET title=%s,personal_message=%s,executor_name=%s,executor_phone=%s,executor_email=%s,executor_address=%s,executor_contact=%s,special_instructions=%s,funeral_wishes=%s,status=%s,approval_status=%s,updated_at=%s,submitted_at=%s WHERE user_id=%s',
                    (data.get('title','My Last Will and Testament'), data.get('personal_message',''),
                     data.get('executor_name',''), executor_phone,
                     data.get('executor_email',''), data.get('executor_address',''),
                     executor_phone,  # For backward compatibility
                     data.get('special_instructions',''), data.get('funeral_wishes',''),
                     status, 'pending', now, now, session['user_id'])
                )
            else:
                # User is saving as draft (only allowed if not yet submitted)
                current_approval = existing['approval_status']
                # If will was pending or rejected, reset approval_status to 'none' so user can resubmit
                # If already approved, keep it approved
                new_approval = 'none' if current_approval in ('pending', 'rejected') else current_approval
                cur.execute(
                    'UPDATE `will` SET title=%s,personal_message=%s,executor_name=%s,executor_phone=%s,executor_email=%s,executor_address=%s,executor_contact=%s,special_instructions=%s,funeral_wishes=%s,status=%s,approval_status=%s,updated_at=%s WHERE user_id=%s',
                    (data.get('title','My Last Will and Testament'), data.get('personal_message',''),
                     data.get('executor_name',''), executor_phone,
                     data.get('executor_email',''), data.get('executor_address',''),
                     executor_phone,  # For backward compatibility
                     data.get('special_instructions',''), data.get('funeral_wishes',''),
                     status, new_approval, now, session['user_id'])
                )
        else:
            cur.execute(
                'INSERT INTO `will` (user_id,title,personal_message,executor_name,executor_phone,executor_email,executor_address,executor_contact,special_instructions,funeral_wishes,status,approval_status,updated_at,submitted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                (session['user_id'], data.get('title','My Last Will and Testament'),
                 data.get('personal_message',''), data.get('executor_name',''),
                 executor_phone, data.get('executor_email',''),
                 data.get('executor_address',''), executor_phone,  # For backward compatibility
                 data.get('special_instructions',''),
                 data.get('funeral_wishes',''), status,
                 'pending' if status == 'finalized' else 'none',
                 now, now if status == 'finalized' else None)
            )
        conn.commit()
        return jsonify({'success': True, 'message': 'Will submitted for review!' if status == 'finalized' else 'Draft saved. You can edit and resubmit anytime.'})
    finally: cur.close(); conn.close()

@app.route('/api/will/delete', methods=['POST'])
def delete_will():
    """Delete an approved/finalized will and reset it so user can create a new one."""
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        user_id = session['user_id']
        # Check if will exists and is approved or finalized
        cur.execute('SELECT id, approval_status, status FROM `will` WHERE user_id=%s', (user_id,))
        existing = cur.fetchone()
        
        if not existing:
            return jsonify({'error': 'No will found'}), 404
        
        # Allow deletion of approved wills or finalized (submitted) wills
        if existing['approval_status'] != 'approved' and existing['status'] != 'finalized':
            return jsonify({'error': 'Only submitted or approved wills can be deleted and rewritten'}), 400
        
        # Delete the will record
        cur.execute('DELETE FROM `will` WHERE user_id=%s', (user_id,))
        conn.commit()
        
        return jsonify({'success': True, 'message': 'Will deleted successfully! You can now create a new will.'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally: cur.close(); conn.close()

@app.route('/api/will/preview')
def will_preview():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    uid = session['user_id']
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `user` WHERE id=%s', (uid,))
        user = row_to_dict(cur.fetchone())
        cur.execute('SELECT * FROM `will` WHERE user_id=%s', (uid,))
        will = row_to_dict(cur.fetchone())
        cur.execute('SELECT * FROM `asset` WHERE user_id=%s', (uid,))
        assets = rows_to_list(cur.fetchall())
        cur.execute('SELECT * FROM `nominee` WHERE user_id=%s', (uid,))
        nominees = rows_to_list(cur.fetchall())
        asset_data = []
        for a in assets:
            cur.execute('SELECT * FROM `asset_allocation` WHERE asset_id=%s', (a['id'],))
            allocs = rows_to_list(cur.fetchall())
            nd = []
            for alloc in allocs:
                cur.execute('SELECT full_name, relationship FROM `nominee` WHERE id=%s', (alloc['nominee_id'],))
                nom = row_to_dict(cur.fetchone())
                if nom: nd.append({'name': nom['full_name'], 'relationship': nom['relationship'], 'percentage': float(alloc['percentage'])})
            asset_data.append({'name': a['asset_name'], 'type': a['asset_type'],
                                'value': float(a.get('estimated_value') or 0), 'nominees': nd})
        return jsonify({
            'user': {'name': user['full_name'], 'email': user['email'], 'address': user.get('address','')},
            'will': {'title': will['title'] if will else 'My Last Will and Testament',
                     'personal_message': will['personal_message'] if will else '',
                     'executor_name': will['executor_name'] if will else '',
                     'executor_phone': will.get('executor_phone', '') if will else '',
                     'executor_email': will.get('executor_email', '') if will else '',
                     'executor_address': will.get('executor_address', '') if will else '',
                     'executor_contact': will['executor_contact'] if will else '',
                     'special_instructions': will['special_instructions'] if will else '',
                     'funeral_wishes': will['funeral_wishes'] if will else '',
                     'date': datetime.now().strftime('%d %B %Y')},
            'assets': asset_data,
            'nominees': [{'name': n['full_name'], 'relationship': n['relationship'],
                          'email': n.get('email',''), 'phone': n.get('phone','')} for n in nominees]
        })
    finally: cur.close(); conn.close()

@app.route('/api/send-will-status-email', methods=['POST'])
def send_will_status_email_route():
    """Send will status update email to user. Admin-only endpoint."""
    if admin_required():
        return jsonify({'error': 'Unauthorized - Admin access required'}), 401
    
    data = request.get_json()
    user_id = data.get('user_id')
    user_email = data.get('email')
    user_name = data.get('name')
    will_title = data.get('will_title', 'My Last Will and Testament')
    status = data.get('status', 'draft')
    message = data.get('message', '')
    
    conn = get_db(); cur = get_cursor(conn)
    try:
        # If user_id is provided, fetch user details from database
        if user_id and not user_email:
            cur.execute('SELECT email, full_name FROM `user` WHERE id=%s', (user_id,))
            user = row_to_dict(cur.fetchone())
            if not user:
                return jsonify({'error': 'User not found'}), 404
            user_email = user['email']
            user_name = user.get('full_name', 'User')
        
        if not user_email or not user_name:
            return jsonify({'error': 'Email and name are required'}), 400
        
        # Send the email
        success, error = send_will_status_email(user_email, user_name, will_title, status, message)
        
        if success:
            return jsonify({'success': True, 'message': f'Will status email sent to {user_email}'})
        else:
            return jsonify({'success': False, 'error': f'Failed to send email: {error}'}), 500
    
    finally: cur.close(); conn.close()

@app.route('/api/notify-will-status', methods=['POST'])
def notify_will_status():
    """Notify user about their will status (user-accessible endpoint)."""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        # Get user and their will information
        cur.execute('''SELECT u.email, u.full_name, w.title, w.status, w.approval_status
                       FROM `user` u
                       LEFT JOIN `will` w ON u.id = w.user_id
                       WHERE u.id=%s''', (session['user_id'],))
        user_will = row_to_dict(cur.fetchone())
        
        if not user_will:
            return jsonify({'error': 'User not found'}), 404
        
        status = user_will.get('status', 'draft')
        approval_status = user_will.get('approval_status', 'none')
        will_title = user_will.get('title', 'My Last Will and Testament')
        message = data.get('message', '')
        
        # Determine email status - use approval_status if available
        email_status = approval_status if approval_status != 'none' else status
        
        success, error = send_will_status_email(
            user_will['email'],
            user_will['full_name'],
            will_title,
            email_status,
            message
        )
        
        if success:
            return jsonify({'success': True, 'message': 'Status email sent successfully'})
        else:
            return jsonify({'success': False, 'error': str(error)}), 500
    
    finally: cur.close(); conn.close()

# ─── Notifications ────────────────────────────────────────────────────────────
@app.route('/api/notifications')
def get_notifications():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `notification` WHERE user_id=%s ORDER BY created_at DESC LIMIT 20', (session['user_id'],))
        notifs = rows_to_list(cur.fetchall())
        cur.execute('SELECT COUNT(*) AS c FROM `notification` WHERE user_id=%s AND is_read=0', (session['user_id'],))
        unread = cur.fetchone()['c']
        for n in notifs: n['created_at'] = fmt_datetime(n.get('created_at'))
        return jsonify({'notifications': notifs, 'unread': unread})
    finally: cur.close(); conn.close()

@app.route('/api/notifications/read', methods=['POST'])
def mark_notifications_read():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('UPDATE `notification` SET is_read=1 WHERE user_id=%s', (session['user_id'],))
        conn.commit()
        return jsonify({'success': True})
    finally: cur.close(); conn.close()

# ─── Profile ──────────────────────────────────────────────────────────────────
@app.route('/profile')
def profile_page():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('profile.html')

@app.route('/api/profile', methods=['GET'])
def get_profile():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db(); cur = get_cursor(conn)
    try:
        cur.execute('SELECT * FROM `user` WHERE id=%s', (session['user_id'],))
        user = row_to_dict(cur.fetchone())
        return jsonify({'full_name': user['full_name'], 'email': user['email'],
                        'phone': user.get('phone',''), 'date_of_birth': user.get('date_of_birth',''),
                        'address': user.get('address',''), 'created_at': fmt_date(user.get('created_at'))})
    finally: cur.close(); conn.close()

@app.route('/api/profile', methods=['PUT'])
def update_profile():
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json()
    conn = get_db(); cur = get_cursor(conn)
    try:
        if 'new_password' in data and data['new_password']:
            cur.execute('SELECT password_hash FROM `user` WHERE id=%s', (session['user_id'],))
            user = cur.fetchone()
            if not check_password_hash(user['password_hash'], data.get('current_password','')):
                return jsonify({'success': False, 'message': 'Current password is incorrect'}), 400
            cur.execute('UPDATE `user` SET password_hash=%s WHERE id=%s',
                        (generate_password_hash(data['new_password']), session['user_id']))
        else:
            cur.execute('UPDATE `user` SET full_name=%s, phone=%s, date_of_birth=%s, address=%s WHERE id=%s',
                        (data.get('full_name'), data.get('phone',''),
                         data.get('date_of_birth',''), data.get('address',''), session['user_id']))
            session['user_name'] = data.get('full_name', session['user_name'])
        conn.commit()
        return jsonify({'success': True, 'message': 'Profile updated successfully'})
    finally: cur.close(); conn.close()

# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("DigiWill running at http://localhost:5000")
    app.run(debug=True, port=5000)
