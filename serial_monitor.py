import serial
import time

# Configure the serial connection
ser = serial.Serial('COM3', 9600, timeout=1)

print("Starting serial monitor...")
print("Press Ctrl+C to stop")

try:
    while True:
        if ser.in_waiting > 0:
            # Read the data
            data = ser.readline().decode('utf-8').strip()
            print(f"Received: {data}")
        time.sleep(0.1)  # Small delay to prevent CPU overuse

except KeyboardInterrupt:
    print("\nClosing serial monitor...")
    ser.close()
except Exception as e:
    print(f"Error: {e}")
    if 'ser' in locals():
        ser.close()