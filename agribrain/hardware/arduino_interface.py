"""Hardware interface for Arduino communication."""
import serial
import serial.tools.list_ports
import json
from datetime import datetime
from typing import Dict, Optional, List, Union

class ArduinoInterface:
    def __init__(self, port: str = "COM3", baud_rate: int = 9600, timeout: int = 1):
        self.port = port
        self.baud_rate = baud_rate
        self.timeout = timeout
        self.connection = None
        self.connected = False

    def connect(self) -> bool:
        """Attempt to connect to the Arduino."""
        try:
            if self.connection is not None:
                self.connection.close()
            
            self.connection = serial.Serial(self.port, self.baud_rate, timeout=self.timeout)
            if not self.connection.is_open:
                self.connection.open()
            
            self.connected = True
            return True
            
        except serial.SerialException as e:
            print(f"Serial connection error: {str(e)}")
            return False
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            return False

    def disconnect(self) -> None:
        """Disconnect from the Arduino."""
        if self.connection:
            self.connection.close()
        self.connected = False
        self.connection = None

    def read_data(self) -> Optional[Dict[str, Union[float, str]]]:
        """Read and parse sensor data from Arduino."""
        if not self.connected or self.connection is None:
            return None
        
        try:
            if self.connection.in_waiting:
                line = self.connection.readline().decode('utf-8').strip()
                if line:
                    try:
                        # Parse JSON data from Arduino
                        data = json.loads(line)
                        data['timestamp'] = datetime.now().isoformat()
                        return data
                    except json.JSONDecodeError:
                        # Fallback for comma-separated values
                        try:
                            parts = line.split(',')
                            if len(parts) >= 4:
                                data = {
                                    'temperature': float(parts[0]),
                                    'humidity': float(parts[1]),
                                    'soil_moisture': float(parts[2]),
                                    'air_quality': float(parts[3]),
                                    'timestamp': datetime.now().isoformat()
                                }
                                return data
                        except:
                            print(f"Could not parse data: {line}")
                            return None
        except Exception as e:
            print(f"Error reading data: {str(e)}")
            self.connected = False
            if self.connection:
                self.connection.close()
            self.connection = None
        return None

    @staticmethod
    def list_ports() -> List[str]:
        """Get a list of available serial ports."""
        return [p.device for p in serial.tools.list_ports.comports()]