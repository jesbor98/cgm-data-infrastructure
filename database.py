import os
import sqlite3

DB_PATH = "data/diabetes.db"

def init_db():
    """Initializes the SQLite database and directory structure."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Log for blood suger datas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS glucose_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            glucose_mmol_L REAL,
            analysis TEXT,
            status_color TEXT
        )
    ''')
    
    # Log for system errors and synchronizing status
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            status TEXT,
            message TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
