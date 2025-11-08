import serial
import time
import json
from pathlib import Path
import random

# Configuration
PORT = "COM4"  # Change this to match your virtual COM port
BAUD_RATE = 9600
STATE_FILE = Path("simulator_state.json")

# Default sensor ranges (same as control panel)
SENSOR_RANGES = {
    "moisture": {"min": 10, "max": 60, "default": 35},
    "humidity": {"min": 20, "max": 90, "default": 55},
    "temp": {"min": 15, "max": 45, "default": 25},
    "air_quality": {"min": 0, "max": 500, "default": 250},
    "nitrogen": {"min": 20, "max": 120, "default": 70}
}

def load_state():
    """Load current sensor values from state file"""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception as e:
            print(f"Error loading state: {e}")
    return {k: v["default"] for k, v in SENSOR_RANGES.items()}

def add_noise(value, noise_factor=0.01):
    """Add small random variations to make values more realistic"""
    noise = random.uniform(-value * noise_factor, value * noise_factor)
    return value + noise

def main():
    print(f"Starting Arduino simulator on {PORT}")
    print("Press Ctrl+C to stop")
    
    try:
        # Open serial port
        ser = serial.Serial(PORT, BAUD_RATE)
        print(f"Serial port {PORT} opened successfully")
        
        while True:
            # Load current state
            state = load_state()
            
            # Add small random variations
            values = {
                "moisture": add_noise(state["moisture"]),
                "humidity": add_noise(state["humidity"]),
                "temp": add_noise(state["temp"]),
                "air_quality": add_noise(state["air_quality"]),
                "nitrogen": add_noise(state["nitrogen"])
            }
            
            # Format data string like real Arduino output
            data = f"{values['moisture']:.1f},{values['humidity']:.1f},{values['temp']:.1f},{values['air_quality']:.1f},{values['nitrogen']:.1f}\n"
            
            # Send via serial port
            ser.write(data.encode())
            print(f"Sent: {data.strip()}")
            
            # Wait before next update
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nSimulator stopped by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'ser' in locals():
            ser.close()
            print("Serial port closed")

if __name__ == "__main__":
    main()