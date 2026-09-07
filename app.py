from fastapi import FastAPI, Query
from pydantic import BaseModel
from datetime import datetime
import sqlite3
from typing import Optional

app = FastAPI(
    title="Diabetes CGM API & DB Dashboard",
    description="DevOps-infrastruktur med SQLite-databas för glukosdata.",
    version="1.2.0"
)

DB_PATH = "data/diabetes.db"

# Create database and table if they don't exist
def init_db():
    import os
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS glucose_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            glucose_mmol_L REAL,
            analysis TEXT,
            status_color TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

low_glucose = 3.9
high_glucose = 13.9

class GlucoseReading(BaseModel):
    value: float

@app.get("/")
def home():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM glucose_readings')
    count = cursor.fetchone()[0]
    conn.close()
    return {
        "status": "Online",
        "database": "SQLite Connected",
        "total_readings_in_db": count,
        "gui_url": "/docs"
    }

# Get history and filter by status color (red, green, orange)
@app.get("/api/glucose/history")
def get_history(status_filter: Optional[str] = Query(None, description="Filtrera på t.ex. 'red', 'green' eller 'orange'")):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Data as dictionaries
    cursor = conn.cursor()
    
    if status_filter:
        cursor.execute('SELECT * FROM glucose_readings WHERE status_color = ? ORDER BY timestamp DESC', (status_filter,))
    else:
        cursor.execute('SELECT * FROM glucose_readings ORDER BY timestamp DESC')
        
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/api/glucose")
def analyze_glucose(data: GlucoseReading):
    val = data.value
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if val < low_glucose:
        status = "WARNING: Hypoglycemia (Low blood sougar)!"
        color = "red"
    elif val > high_glucose:
        status = "WARNING: Hyperglycemia (High blood sugar)!"
        color = "orange"
    else:
        status = "The value is within the target range (TIR)."
        color = "green"
        
    # Spara i SQLite-databasen
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO glucose_readings (timestamp, glucose_mmol_L, analysis, status_color)
        VALUES (?, ?, ?, ?)
    ''', (timestamp, val, status, color))
    conn.commit()
    conn.close()
        
    return {
        "timestamp": timestamp,
        "glucose_mmol_L": val,
        "analysis": status,
        "status_color": color
    }
