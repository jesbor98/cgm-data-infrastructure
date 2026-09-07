from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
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
warning_message_low = "WARNING: Hypoglycemia (Low blood sugar)!"
warning_message_high = "WARNING: Hyperglycemia (High blood sugar)!"
message_within_range = "The value is within the target range (TIR)."

class GlucoseReading(BaseModel):
    value: float

@app.get("/", response_class=HTMLResponse)
def home():
        return """
        <!doctype html>
        <html lang="sv">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Glucose Overview</title>
            <style>
                :root { --ink:#17211b; --muted:#65736a; --paper:#f5f7f2; --panel:#fff; --line:#dce5db; --green:#237a57; --green-soft:#e4f3eb; --orange:#c46b20; --orange-soft:#fff0df; --red:#b53b42; --red-soft:#fde6e6; }
                * { box-sizing:border-box; }
                body { margin:0; color:var(--ink); background:radial-gradient(circle at 10% 0%, #e5f2e8 0, transparent 32%), var(--paper); font-family:Georgia, 'Times New Roman', serif; }
                .shell { width:min(1120px, calc(100% - 40px)); margin:0 auto; padding:42px 0 64px; }
                header { display:flex; justify-content:space-between; align-items:end; gap:24px; margin-bottom:34px; }
                .eyebrow { margin:0 0 10px; color:var(--green); font:700 12px/1.2 Arial,sans-serif; letter-spacing:.13em; text-transform:uppercase; }
                h1 { margin:0; font-size:clamp(36px, 6vw, 64px); line-height:.95; font-weight:500; letter-spacing:-.03em; }
                .subtitle { max-width:310px; margin:0; color:var(--muted); font:15px/1.5 Arial,sans-serif; }
                .grid { display:grid; grid-template-columns:1.25fr .75fr; gap:18px; }
                .panel { background:rgba(255,255,255,.86); border:1px solid var(--line); border-radius:8px; padding:25px; box-shadow:0 10px 30px rgba(29,58,38,.05); }
                .panel h2 { margin:0 0 18px; font-size:23px; font-weight:500; }
                .form-row { display:flex; gap:12px; align-items:end; }
                label { display:block; flex:1; color:var(--muted); font:12px/1.3 Arial,sans-serif; }
                input { display:block; width:100%; margin-top:7px; padding:13px 14px; border:1px solid #c9d6ca; border-radius:5px; color:var(--ink); background:#fbfcfa; font:18px Georgia,serif; }
                input:focus { outline:2px solid #a8d5b9; border-color:var(--green); }
                button { padding:14px 18px; border:0; border-radius:5px; color:white; background:var(--green); cursor:pointer; font:700 13px Arial,sans-serif; }
                button:hover { background:#185c40; }
                button:disabled { opacity:.6; cursor:wait; }
                .result { min-height:58px; margin-top:20px; padding:15px; border-radius:5px; font:14px/1.45 Arial,sans-serif; }
                .result.empty { color:var(--muted); background:#f2f5f1; }
                .result.green { color:#17613f; background:var(--green-soft); }
                .result.orange { color:#8c4b15; background:var(--orange-soft); }
                .result.red { color:#8f2930; background:var(--red-soft); }
                .metrics { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }
                .metric { padding:15px; border-left:3px solid var(--green); background:#f7faf6; }
                .metric strong { display:block; font-size:29px; font-weight:500; }
                .metric span { color:var(--muted); font:11px Arial,sans-serif; }
                .history { grid-column:1/-1; }
                .history-head { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:10px; }
                select { padding:8px 10px; border:1px solid var(--line); border-radius:4px; background:white; color:var(--ink); }
                table { width:100%; border-collapse:collapse; font:14px Arial,sans-serif; }
                th { color:var(--muted); text-align:left; font-size:11px; text-transform:uppercase; letter-spacing:.08em; }
                th,td { padding:13px 8px; border-bottom:1px solid var(--line); }
                .pill { display:inline-block; padding:5px 9px; border-radius:20px; font-size:11px; font-weight:700; }
                .pill.green { color:#17613f; background:var(--green-soft); } .pill.orange { color:#8c4b15; background:var(--orange-soft); } .pill.red { color:#8f2930; background:var(--red-soft); }
                .empty-history { color:var(--muted); padding:20px 0; font:14px Arial,sans-serif; }
                @media (max-width:700px) { .shell { width:min(100% - 24px, 560px); padding-top:28px; } header { display:block; } .subtitle { margin-top:18px; } .grid { grid-template-columns:1fr; } .form-row { align-items:stretch; flex-direction:column; } button { width:100%; } .history { grid-column:auto; overflow:auto; } table { min-width:580px; } }
            </style>
        </head>
        <body>
            <main class="shell">
                <header><div><p class="eyebrow">CGM data infrastructure</p><h1>Overview</h1></div><p class="subtitle">Register a value, see the analysis directly and follow your history in SQLite.</p></header>
                <section class="grid">
                    <div class="panel"><h2>New glucose values</h2><form id="reading-form"><div class="form-row"><label for="value">Value in mmol/L<input id="value" name="value" type="number" min="0" max="40" step="0.1" placeholder="5.6" required></label><button type="submit">Analyze value</button></div></form><div id="result" class="result empty">Your latest result will be displayed here.</div></div>
                    <div class="panel"><h2>Overview</h2><div class="metrics"><div class="metric"><strong id="total">–</strong><span>total measurements</span></div><div class="metric"><strong id="in-range">–</strong><span>within target range</span></div><div class="metric"><strong id="alerts">–</strong><span>alerts</span></div></div></div>
                    <div class="panel history"><div class="history-head"><h2>History</h2><select id="filter" aria-label="Filter history"><option value="">All values</option><option value="green">Within target</option><option value="orange">High</option><option value="red">Low</option></select></div><div id="history-content" class="empty-history">Loading measurements...</div></div>
                </section>
            </main>
            <script>
                const form = document.querySelector('#reading-form');
                const result = document.querySelector('#result');
                const historyContent = document.querySelector('#history-content');
                const filter = document.querySelector('#filter');
                const escapeHtml = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[char]));
                async function loadHistory() {
                    const query = filter.value ? `?status_filter=${filter.value}` : '';
                    const response = await fetch(`/api/glucose/history${query}`);
                    const rows = await response.json();
                    document.querySelector('#total').textContent = rows.length;
                    document.querySelector('#in-range').textContent = rows.filter(row => row.status_color === 'green').length;
                    document.querySelector('#alerts').textContent = rows.filter(row => row.status_color !== 'green').length;
                    if (!rows.length) { historyContent.innerHTML = '<div class="empty-history">Inga mätningar matchar filtret.</div>'; return; }
                    historyContent.innerHTML = `<table><thead><tr><th>Time</th><th>Glucose</th><th>Assesment</th></tr></thead><tbody>${rows.map(row => `<tr><td>${escapeHtml(row.timestamp)}</td><td><strong>${escapeHtml(row.glucose_mmol_L)} mmol/L</strong></td><td><span class="pill ${escapeHtml(row.status_color)}">${escapeHtml(row.analysis.replace('WARNING: ', ''))}</span></td></tr>`).join('')}</tbody></table>`;
                }
                form.addEventListener('submit', async event => { event.preventDefault(); const button = form.querySelector('button'); button.disabled = true; try { const response = await fetch('/api/glucose', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({value:Number(document.querySelector('#value').value)}) }); const data = await response.json(); result.className = `result ${data.status_color}`; result.textContent = `${data.glucose_mmol_L} mmol/L: ${data.analysis}`; form.reset(); await loadHistory(); } catch (error) { result.className = 'result red'; result.textContent = 'Kunde inte spara värdet. Kontrollera att API:t körs.'; } finally { button.disabled = false; } });
                filter.addEventListener('change', loadHistory); loadHistory();
            </script>
        </body></html>
        """

# Get history and filter by status color (red, green, orange)
@app.get("/api/glucose/history")
def get_history(status_filter: Optional[str] = Query(None, description="Filter at t.ex. 'red', 'green' eller 'orange'")):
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
        status = warning_message_low
        color = "red"
    elif val > high_glucose:
        status = warning_message_high
        color = "orange"
    else:
        status = message_within_range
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
