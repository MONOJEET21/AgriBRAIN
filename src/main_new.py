from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import uvicorn
import pywhatkit
import json
import os
from dotenv import load_dotenv

from arduino_handler import ArduinoConnection
from gpt_handler import GPTHandler

load_dotenv()

app = FastAPI()
arduino = ArduinoConnection()
gpt_handler = GPTHandler()

class Message(BaseModel):
    phone_number: str
    message: str

@app.on_event("startup")
async def startup_event():
    if not arduino.connect():
        raise HTTPException(status_code=500, detail="Failed to connect to Arduino")
    
    import threading
    threading.Thread(target=arduino_monitoring_task, daemon=True).start()

def arduino_monitoring_task():
    def process_data(data: Dict[str, Any]):
        processed_data = gpt_handler.process_data(data)
        if phone_number := os.getenv('WHATSAPP_NUMBER'):
            send_whatsapp_message(phone_number, json.dumps(processed_data, indent=2))
    
    arduino.set_callback(process_data)
    arduino.start_monitoring()

@app.post("/send-message")
async def send_message(message: Message):
    try:
        send_whatsapp_message(message.phone_number, message.message)
        return {"status": "success", "message": "Message sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def send_whatsapp_message(phone_number: str, message: str):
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
    data = arduino.read_data()
    if not data:
        raise HTTPException(status_code=404, detail="No data available")
    return data

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)