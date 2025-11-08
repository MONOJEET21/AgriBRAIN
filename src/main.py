from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn
import pywhatkit
from datetime import datetime
import json
import os
from dotenv import load_dotenv
import logging
import sys
import traceback

from src.arduino_handler import ArduinoConnection
# Lazy/optional handlers - avoid constructing heavy handlers at import/startup
# They can be created later if needed to avoid startup side-effects on Windows
# from src.gpt_handler import GPTHandler
# from src.weaviate_handler import WeaviateHandler

load_dotenv()

app = FastAPI()
arduino = ArduinoConnection()
# don't instantiate GPT/Weaviate handlers at import time to avoid startup failures
gpt_handler = None
weaviate_handler = None

class Message(BaseModel):
    phone_number: str
    message: str

@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup"""
    try:
        # NOTE: skip automatic Arduino serial connect during startup to avoid blocking or
        # platform-specific issues (we'll rely on the NDJSON fallback in `arduino.read_data`).
        logging.info("Startup: skipping automatic Arduino serial connect; /arduino-data will read NDJSON fallback if present.")
    except Exception:
        logging.error('Exception during startup logging:\n' + traceback.format_exc())
        raise


def _log_unhandled(exc_type, exc_value, exc_tb):
    logging.error("Unhandled exception:")
    logging.error(''.join(traceback.format_exception(exc_type, exc_value, exc_tb)))


sys.excepthook = _log_unhandled


@app.on_event("shutdown")
def shutdown_event():
    logging.info("Application shutdown event triggered")
    # If you want automatic background processing, start the monitoring thread manually (or call a control endpoint).

def arduino_monitoring_task():
    """Background task to monitor Arduino data"""
    def process_data(data: Dict[str, Any]):
        # Process data through GPT
        processed_data = gpt_handler.process_data(data)
        
        # Store in Weaviate
        weaviate_handler.store_data(processed_data)
        
        # Send to WhatsApp if configured
        if phone_number := os.getenv('WHATSAPP_NUMBER'):
            send_whatsapp_message(phone_number, json.dumps(processed_data, indent=2))
    
    arduino.set_callback(process_data)
    arduino.start_monitoring()

@app.post("/send-message")
async def send_message(message: Message):
    """Send a WhatsApp message"""
    try:
        send_whatsapp_message(message.phone_number, message.message)
        return {"status": "success", "message": "Message sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def send_whatsapp_message(phone_number: str, message: str):
    """Send WhatsApp message using pywhatkit"""
    now = datetime.now()
    try:
        pywhatkit.sendwhatmsg_instantly(
            phone_number,
            message,
            wait_time=15
        )
        return True
    except Exception as e:
        print(f"Error sending WhatsApp message: {e}")
        return False

@app.get("/arduino-data")
async def get_arduino_data():
    """Get latest Arduino data"""
    data = arduino.read_data()
    if not data:
        raise HTTPException(status_code=404, detail="No data available")
    return data

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)