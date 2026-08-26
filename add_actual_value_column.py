import mysql.connector

DB_CONFIG = {
    'host':     'localhost',
    'port':     3306,
    'user':     'root',
    'password': '',
    'database': 'digiwill_db',
    'charset':  'utf8mb4',
    'use_pure':  True,
    'connection_timeout': 10
}

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Check if column already exists
    cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='asset' AND COLUMN_NAME='actual_value' AND TABLE_SCHEMA='digiwill_db'")
    if not cur.fetchone():
        # Add the column if it doesn't exist
        cur.execute('ALTER TABLE `asset` ADD COLUMN actual_value DECIMAL(15,2) DEFAULT 0 AFTER estimated_value')
        conn.commit()
        print('✓ Column actual_value added successfully!')
    else:
        print('✓ Column actual_value already exists')
    
    cur.close()
    conn.close()
except Exception as e:
    print(f'✗ Error: {e}')
