from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from datetime import datetime
import sqlite3
from typing import Optional

# Importera databashanteringen från vår nya modul
from database import DB_PATH, init_db

app = FastAPI(
    title="Diabetes CGM API & DB Dashboard",
    description="DevOps infrastructure with an SQLite database for glucose data.",
    version="1.2.0"
)

# Kör databas-initieringen
init_db()

LOW_GLUCOSE = 3.9
HIGH_GLUCOSE = 13.9
WARNING_MESSAGE_LOW = "WARNING: Hypoglycemia (Low blood sugar)!"
WARNING_MESSAGE_HIGH = "WARNING: Hyperglycemia (High blood sugar)!"
MESSAGE_WITHIN_RANGE = "The value is within the target range (TIR)."

class GlucoseReading(BaseModel):
    value: float

@app.post("/api/glucose/analyze")
def analyze_and_store(reading: GlucoseReading):
    val = reading.value
    timestamp = datetime.now().isoformat()
    
    if val < LOW_GLUCOSE:
        analysis = WARNING_MESSAGE_LOW
        status_color = "red"
    elif val > HIGH_GLUCOSE:
        analysis = WARNING_MESSAGE_HIGH
        status_color = "orange"
    else:
        analysis = MESSAGE_WITHIN_RANGE
        status_color = "green"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO glucose_readings (timestamp, glucose_mmol_L, analysis, status_color)
        VALUES (?, ?, ?, ?)
    ''', (timestamp, val, analysis, status_color))
    conn.commit()
    conn.close()
    
    return {
        "status_color": status_color,
        "analysis": analysis,
        "glucose_mmol_L": val,
        "timestamp": timestamp
    }


@app.get("/api/system/status")
def get_system_status():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM system_logs ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    else:
        return {"status": "UNKNOWN", "message": "No logs recorded yet."}


@app.get("/api/glucose/history")
def get_history(status_filter: Optional[str] = Query(None)):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if status_filter:
        cursor.execute('''
            SELECT * FROM glucose_readings 
            WHERE status_color = ? 
            ORDER BY id DESC
        ''', (status_filter,))
    else:
        cursor.execute('SELECT * FROM glucose_readings ORDER BY id DESC')
        
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

@app.get("/", response_class=HTMLResponse)
def home():
    # Läser in HTML-koden direkt från den separata filen
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()
