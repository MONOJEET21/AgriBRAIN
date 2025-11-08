from fastapi import FastAPI, HTTPException
from src.arduino_handler import ArduinoConnection

app = FastAPI()
arduino = ArduinoConnection()

@app.get("/arduino-data")
async def arduino_data():
    data = arduino.read_data()
    if not data:
        raise HTTPException(status_code=404, detail="No data available")
    return data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
