
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime


low_glucose = 3.9
high_glucose = 13.9


app = FastAPI(
    title="Diabetes CGM API & Dashboard",
    description="DevOps-infrastructure for managing glucose data.",
    version="1.0.0"
)

# Structure for how data is expected to be received in the API
class GlucoseReading(BaseModel):
    value: float  # mmol/L

@app.get("/")
def home():
    return {
        "status": "Online",
        "system": "Diabetes Monitoring Pipeline",
        "gui_url": "/docs"
    }

@app.post("/api/glucose")
def analyze_glucose(data: GlucoseReading):
    val = data.value
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if val < low_glucose:
        status = "WARNING: Hypoglycemia (Low blood sugar)!"
        color = "red"
    elif val > high_glucose:
        status = "WARNING: Hyperglycemia (High blood sugar)!"
        color = "orange"
    else:
        status = "Blood sugar is within the target range (TIR)."
        color = "green"
        
    return {
        "timestamp": timestamp,
        "glucose_mmol_L": val,
        "analysis": status,
        "status_color": color
    }
