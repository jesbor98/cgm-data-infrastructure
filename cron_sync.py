import os
import sqlite3
from datetime import datetime
import requests

from database import DB_PATH
from app import LOW_GLUCOSE, HIGH_GLUCOSE, WARNING_MESSAGE_LOW, WARNING_MESSAGE_HIGH, MESSAGE_WITHIN_RANGE

SUGARMATE_URL = os.getenv("SUGARMATE_API_URL")

def log_system_status(status, message):
    """Logs sync success or failure to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO system_logs (timestamp, status, message) VALUES (?, ?, ?)",
        (datetime.now().isoformat(), status, message)
    )
    conn.commit()
    conn.close()

def fetch_and_store_tandem_data():
    if not SUGARMATE_URL or "DITT_NUMMER" in SUGARMATE_URL:
        log_system_status("ERROR", "SUGARMATE_API_URL is missing or not configured.")
        print("Sync skipped: API URL not configured.")
        return

    try:
        response = requests.get(SUGARMATE_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        glucose_mgdl = data.get("value")
        if not glucose_mgdl:
            log_system_status("WARNING", "API responded but contained no glucose value.")
            return
            
        glucose_mmol_L = round(glucose_mgdl / 18.0155, 1)
        timestamp = data.get("time", datetime.now().isoformat())

        if glucose_mmol_L < LOW_GLUCOSE:
            analysis = WARNING_MESSAGE_LOW
            status_color = "red"
        elif glucose_mmol_L > HIGH_GLUCOSE:
            analysis = WARNING_MESSAGE_HIGH
            status_color = "orange"
        else:
            analysis = MESSAGE_WITHIN_RANGE
            status_color = "green"

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # No douplets
        cursor.execute("SELECT id FROM glucose_readings WHERE timestamp = ?", (timestamp,))
        if cursor.fetchone():
            conn.close()
            # No new readings available since last sync, but reads the API successfully
            log_system_status("SUCCESS", "No new readings available since last sync.")
            return

        cursor.execute('''
            INSERT INTO glucose_readings (timestamp, glucose_mmol_L, analysis, status_color)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, glucose_mmol_L, analysis, status_color))
        
        conn.commit()
        conn.close()
        
        # Log successful synchronization
        log_system_status("SUCCESS", f"Successfully synced reading: {glucose_mmol_L} mmol/L")
        print(f"Synced: {glucose_mmol_L} mmol/L")

    except Exception as e:
        error_msg = f"Network or API Error: {str(e)}"
        log_system_status("ERROR", error_msg)
        print(f"Sync failed: {error_msg}")

if __name__ == "__main__":
    fetch_and_store_tandem_data()
