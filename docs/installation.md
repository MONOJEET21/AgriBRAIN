# Installation and Setup Guide

## Prerequisites

### Hardware Requirements
1. Arduino Uno/Nano
2. Sensors:
   - DHT11 Temperature and Humidity Sensor
   - Soil Moisture Sensor
   - MQ135 Air Quality Sensor
3. Connecting wires
4. USB cable for Arduino

### Software Requirements
1. Python 3.8 or higher
2. Arduino IDE
3. Required Python packages (see requirements.txt)

## Installation Steps

### 1. Arduino Setup
1. Connect the sensors according to the wiring diagram in `docs/wiring.md`
2. Install Arduino IDE from [arduino.cc](https://www.arduino.cc/en/software)
3. Install required Arduino libraries:
   - ArduinoJson
   - DHT Sensor Library
4. Upload the code from `arduino_code/agribrain_sensor.ino` to your Arduino

### 2. Python Environment Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Configuration
1. Copy `.env.example` to `.env`
2. Edit `.env` with your credentials:
   - Twilio credentials (for WhatsApp notifications)
   - Weather API key
   - Default settings

### 4. Running the Dashboard
```bash
streamlit run agribrain/dashboard.py
```

## Troubleshooting

### Common Issues

1. **Port Access Denied**
   - Ensure no other program is using the COM port
   - Try unplugging and replugging the Arduino
   - Check if you have the necessary permissions

2. **Sensor Reading Errors**
   - Verify wiring connections
   - Check sensor power supply
   - Ensure correct pin assignments in code

3. **WhatsApp Notifications Not Working**
   - Verify Twilio credentials
   - Check phone number format (include country code)
   - Ensure WhatsApp number is registered with Twilio

4. **Dashboard Not Loading**
   - Check if Streamlit is installed
   - Verify Python path settings
   - Check for port conflicts

## Configuration Guide

### Environment Variables
- `ARDUINO_PORT`: COM port for Arduino (e.g., COM3)
- `ARDUINO_BAUD_RATE`: Serial communication speed (default: 9600)
- `TWILIO_ACCOUNT_SID`: Your Twilio account SID
- `TWILIO_AUTH_TOKEN`: Your Twilio auth token
- `TWILIO_PHONE_NUMBER`: Your Twilio WhatsApp number
- `WEATHER_API_KEY`: OpenWeatherMap API key
- `DEFAULT_CITY`: Default city for weather data

### Dashboard Settings
- Maximum data points: 100 (configurable in settings.json)
- Update interval: 0.1 seconds (configurable)
- Chart refresh rate: 2 seconds