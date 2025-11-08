import serial
from typing import Callable, Optional
import json
from dotenv import load_dotenv
import os
from pathlib import Path
import time
from datetime import datetime, timezone

load_dotenv()


class ArduinoConnection:
    def __init__(self):
        self.port = os.getenv('ARDUINO_PORT', 'COM3')
        self.baud_rate = int(os.getenv('BAUD_RATE', '9600'))
        self.serial = None
        self.callback: Optional[Callable] = None

    def connect(self):
        """Establish connection with Arduino"""
        try:
            # Try to open serial port. If it fails, leave serial=None and continue.
            self.serial = serial.Serial(self.port, self.baud_rate, timeout=1)
            print(f"Connected to Arduino on {self.port}")
            return True
        except Exception as e:
            print(f"Warning: could not open serial port {self.port}: {e}")
            self.serial = None
            return False

    def read_data(self) -> Optional[dict]:
        """Read data from Arduino. If serial is not available, try to read the last line
        from `arduino_output.ndjson` (useful for local development with simulator)."""
        # If a serial connection is present, prefer reading from it
        try:
            if self.serial:
                if self.serial.in_waiting:
                    data = self.serial.readline().decode('utf-8').strip()
                    try:
                        return json.loads(data)
                    except json.JSONDecodeError:
                        return {"data": data}
                else:
                    return None
        except Exception as e:
            print(f"Error reading from Arduino serial: {e}")

        # Fallback: try to read the last JSON line from arduino_output.ndjson
        try:
            p = Path(os.getcwd()) / 'arduino_output.ndjson'
            if not p.exists():
                return None
            # read last non-empty line
            with p.open('r', encoding='utf-8') as fh:
                lines = [l for l in fh.read().splitlines() if l.strip()]
            if not lines:
                return None
            last = lines[-1]
            try:
                rec = json.loads(last)
                # if record has parsed key, return that wrapper, else return rec
                return rec
            except Exception:
                # Try to parse labeled Arduino-style string like:
                # "MOIST:57.2;HUM:56.7;TEMP:23.5;AQ:114.0;NIT:54.9"
                raw = last.strip()
                parsed = {}
                try:
                    for part in raw.split(";"):
                        if not part or ":" not in part:
                            continue
                        k, v = part.split(":", 1)
                        key = k.strip().upper()
                        val = v.strip()
                        # Map short keys to expected field names
                        mapping = {
                            "MOIST": "moisture",
                            "HUM": "humidity",
                            "TEMP": "temp",
                            "AQ": "air_quality",
                            "NIT": "nitrogen",
                        }
                        field = mapping.get(key, key.lower())
                        try:
                            parsed[field] = float(val)
                        except ValueError:
                            parsed[field] = val
                    if parsed:
                        return {"timestamp": datetime.now(timezone.utc).isoformat(), "parsed": parsed}
                except Exception:
                    pass
                return {"data": raw}
        except Exception as e:
            print(f"Error reading NDJSON fallback: {e}")
            return None

    def set_callback(self, callback: Callable):
        """Set callback function for data processing"""
        self.callback = callback

    def start_monitoring(self):
        """Start continuous monitoring of Arduino data"""
        while True:
            data = self.read_data()
            if data and self.callback:
                self.callback(data)
            time.sleep(0.5)

    def close(self):
        """Close the serial connection"""
        if self.serial:
            try:
                self.serial.close()
            except Exception:
                pass
            print("Arduino connection closed")