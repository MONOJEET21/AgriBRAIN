# Hardware Wiring Guide

## Component List
1. Arduino Uno/Nano
2. DHT11 Temperature & Humidity Sensor
3. Capacitive Soil Moisture Sensor
4. MQ135 Air Quality Sensor
5. Connecting wires
6. Breadboard (optional)

## Pin Connections

### DHT11 Temperature & Humidity Sensor
```
DHT11 Pin | Arduino Pin
----------|------------
VCC       | 5V
GND       | GND
DATA      | D2
```

### Soil Moisture Sensor
```
Soil Sensor Pin | Arduino Pin
----------------|------------
VCC            | 5V
GND            | GND
AO (Analog)    | A0
```

### MQ135 Air Quality Sensor
```
MQ135 Pin | Arduino Pin
-----------|------------
VCC        | 5V
GND        | GND
AO         | A1
```

## Wiring Diagram
```
Arduino Uno                 Sensors
-----------                --------
     5V -----+------------> DHT11 VCC
            |
            +-------------> Soil Sensor VCC
            |
            +-------------> MQ135 VCC
            
    GND -----+------------> DHT11 GND
            |
            +------------> Soil Sensor GND
            |
            +------------> MQ135 GND
            
     D2 --------------------> DHT11 DATA
     A0 --------------------> Soil Sensor AO
     A1 --------------------> MQ135 AO
```

## Important Notes

1. **Power Supply**
   - Ensure stable 5V power supply
   - Don't exceed maximum current draw
   - Use external power if needed

2. **Sensor Placement**
   - DHT11: Away from direct heat/sunlight
   - Soil Sensor: Insert properly in soil
   - MQ135: Allow proper air flow

3. **Maintenance**
   - Clean sensors regularly
   - Check for loose connections
   - Calibrate sensors if needed

## Troubleshooting

1. **Erratic Readings**
   - Check power supply stability
   - Verify wire connections
   - Ensure proper grounding

2. **No Readings**
   - Check pin connections
   - Verify sensor power
   - Test sensors individually

3. **Inaccurate Readings**
   - Calibrate sensors
   - Check for interference
   - Verify sensor placement