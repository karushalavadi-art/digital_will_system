# DigiWill — Digital Will & Asset Nominee System
### BCA Final Year Project

## Tech Stack
- **Frontend** : HTML5, CSS3, Vanilla JavaScript
- **Backend**  : Python 3, Flask
- **Database** : MySQL (mysql-connector-python)
- **Email**    : Python smtplib (Gmail SMTP)

---

## Step 1 — Install MySQL
Download and install MySQL Community Server:
https://dev.mysql.com/downloads/mysql/

During installation, set a root password — remember it!

---

## Step 2 — Install Python Dependencies

```bash
pip install Flask Werkzeug mysql-connector-python
```

---

## Step 3 — Configure Database in app.py

Open `app.py` and update the DB_CONFIG section:

```python
DB_CONFIG = {
    'host':     'localhost',
    'port':     3306,
    'user':     'root',           # your MySQL username
    'password': 'your_password',  # your MySQL root password
    'database': 'digiwill_db',    # leave as is
}
```

The database `digiwill_db` will be created automatically when you run the app.

---

## Step 4 — Run the App

```bash
python app.py
```

On first run:
- Creates the MySQL database `digiwill_db`
- Creates all 7 tables automatically
- Creates default admin account

---

## Step 5 — Open in Browser

```
User Site  → http://localhost:5000
Admin Panel→ http://localhost:5000/admin/login
```

### Default Admin Login
- Username: `admin`
- Password: `admin123`

---

## Database Tables (MySQL)

| Table              | Purpose                            |
|--------------------|------------------------------------|
| user               | Registered users                   |
| asset              | Assets (bank, property, crypto...) |
| nominee            | Beneficiaries with ID proof        |
| asset_allocation   | Asset → Nominee % mapping          |
| will               | Will document + approval status    |
| admin              | Admin credentials                  |
| notification       | In-app notifications               |

---

## MySQL vs SQLite — What Changed

| Feature          | SQLite (old)       | MySQL (new)              |
|------------------|--------------------|--------------------------|
| Module           | sqlite3            | mysql.connector          |
| Placeholder      | ?                  | %s                       |
| Auto increment   | AUTOINCREMENT      | AUTO_INCREMENT           |
| Default datetime | datetime('now')    | NOW()                    |
| Connection       | File-based         | Server-based             |
| Multiple users   | Limited            | Full support             |

---

## Project Structure

```
digital_will_system/
├── app.py              ← Flask backend + MySQL
├── requirements.txt    ← Dependencies
├── README.md           ← This file
├── static/
│   ├── css/main.css    ← Light theme stylesheet
│   └── js/main.js      ← Shared JS utilities
└── templates/
    ├── base.html           ← Layout with sidebar
    ├── index.html          ← Landing page
    ├── login.html          ← User + Admin login (tabbed)
    ├── register.html       ← Registration
    ├── dashboard.html      ← Stats overview
    ├── assets.html         ← Asset management
    ├── nominees.html       ← Nominee management
    ├── allocations.html    ← Asset allocation
    ├── will.html           ← Will creation + preview
    ├── profile.html        ← User profile
    ├── admin_login.html    ← Admin login (standalone)
    └── admin_dashboard.html← Admin panel
```
