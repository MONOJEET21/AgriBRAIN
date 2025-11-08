import serial
import time

print("Attempting to connect to Arduino on COM3...")

try:
    # Open serial port with explicit settings
    ser = serial.Serial(
        port='COM3',
        baudrate=9600,
        bytesize=serial.EIGHTBITS,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_ONE,
        timeout=1,
        write_timeout=1
    )
    
    print(f"Successfully opened {ser.name}")
    print("Waiting for data...")
    
    try:
        # Read 10 lines or until Ctrl+C
        count = 0
        while count < 10:
            if ser.in_waiting:
                line = ser.readline().decode('utf-8').strip()
                print(f"Data received: {line}")
                count += 1
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\nStopped by user")
    finally:
        print("Closing serial port...")
        ser.close()
        
except serial.SerialException as e:
    print(f"Error opening serial port: {str(e)}")
except Exception as e:
    print(f"Unexpected error: {str(e)}")
finally:
    print("Script finished")