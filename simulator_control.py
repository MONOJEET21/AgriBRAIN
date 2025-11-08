import streamlit as st
import json
from pathlib import Path
import time
from datetime import datetime, timezone

# Configure page
st.set_page_config(
    page_title="Arduino Sensor Simulator",
    layout="wide"
)

st.title("Arduino Sensor Simulator Control Panel")

# File paths
STATE_FILE = Path("simulator_state.json")
OUTPUT_FILE = Path("arduino_output.ndjson")

# Default ranges and initial values for each sensor
SENSOR_RANGES = {
    "moisture": {"min": 0, "max": 100, "default": 50, "step": 1},
    "humidity": {"min": 20, "max": 90, "default": 55, "step": 1},
    "temp": {"min": 0, "max": 50, "default": 25, "step": 1},
    "air_quality": {"min": 0, "max": 500, "default": 250, "step": 1},
    "nitrogen": {"min": 0, "max": 200, "default": 100, "step": 1}
}

def load_state():
    """Load current sensor values or return defaults."""
    state = {k: v["default"] for k, v in SENSOR_RANGES.items()}
    
    if STATE_FILE.exists():
        try:
            saved_state = json.loads(STATE_FILE.read_text())
            # Only use saved values that exist in our current sensor set
            for key in SENSOR_RANGES:
                if key in saved_state:
                    state[key] = saved_state[key]
        except Exception:
            pass
    
    return state

def save_state(state):
    # Save to state file for simulator
    STATE_FILE.write_text(json.dumps(state))
    
    # Also append to NDJSON output file
    output = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "parsed": state
    }
    with OUTPUT_FILE.open('a') as f:
        f.write(json.dumps(output) + '\n')

# Initialize session state with defaults
st.session_state.sensor_values = load_state()

# Create columns for sensors
col1, col2 = st.columns(2)

with col1:
    st.subheader("Environmental Sensors")
    # Temperature, Humidity
    new_temp = st.slider(
        "Temperature (°C)",
        min_value=SENSOR_RANGES["temp"]["min"],
        max_value=SENSOR_RANGES["temp"]["max"],
        value=st.session_state.sensor_values["temp"],
        step=SENSOR_RANGES["temp"]["step"],
        key="temperature_slider"  # Changed key to be unique
    )
    
    new_humidity = st.slider(
        "Humidity (%)",
        min_value=SENSOR_RANGES["humidity"]["min"],
        max_value=SENSOR_RANGES["humidity"]["max"],
        value=st.session_state.sensor_values["humidity"],
        step=SENSOR_RANGES["humidity"]["step"],
        key="humidity_slider"
    )

with col2:
    st.subheader("Soil Sensors")
    # Moisture, Nitrogen, Air Quality
    new_moisture = st.slider(
        "Soil Moisture (%)",
        min_value=SENSOR_RANGES["moisture"]["min"],
        max_value=SENSOR_RANGES["moisture"]["max"],
        value=st.session_state.sensor_values["moisture"],
        step=SENSOR_RANGES["moisture"]["step"],
        key="soil_moisture_slider"  # Changed key to be unique
    )
    
    new_nitrogen = st.slider(
        "Nitrogen Level (ppm)",
        min_value=SENSOR_RANGES["nitrogen"]["min"],
        max_value=SENSOR_RANGES["nitrogen"]["max"],
        value=st.session_state.sensor_values["nitrogen"],
        step=SENSOR_RANGES["nitrogen"]["step"],
        key="soil_nitrogen_slider"  # Changed key to be unique
    )
    
    new_air_quality = st.slider(
        "Soil Air Quality",
        min_value=SENSOR_RANGES["air_quality"]["min"],
        max_value=SENSOR_RANGES["air_quality"]["max"],
        value=st.session_state.sensor_values["air_quality"],
        step=SENSOR_RANGES["air_quality"]["step"],
        key="soil_air_quality_slider"
    )

# Update state if any value changed
new_values = {
    "moisture": new_moisture,
    "humidity": new_humidity,
    "temp": new_temp,
    "air_quality": new_air_quality,
    "nitrogen": new_nitrogen
}

if new_values != st.session_state.sensor_values:
    st.session_state.sensor_values = new_values
    save_state(new_values)
    st.success("✅ Values updated and saved to arduino_output.ndjson")

# Show current values
st.subheader("Current Sensor Values")
st.json(new_values)

# Add some helpful information
st.markdown("""
---
### How it works
1. Adjust the sliders to set sensor values
2. Values are automatically saved to `simulator_state.json`
3. Each update is also appended to `arduino_output.ndjson` in the correct format
4. The backend API will read these values when serial port is not available
""")
import json
from pathlib import Path
import time

# Configure page
st.set_page_config(
    page_title="Arduino Simulator Controls",
    layout="wide"
)

st.title("Arduino Sensor Simulator Controls")

# File to store current sensor values (shared between UI and simulator)
STATE_FILE = Path("simulator_state.json")

# Default ranges and initial values for each sensor
SENSOR_RANGES = {
    "moisture": {"min": 10, "max": 60, "default": 35, "step": 0.1},
    "humidity": {"min": 20, "max": 90, "default": 55, "step": 0.1},
    "temp": {"min": 15, "max": 45, "default": 25, "step": 0.1},
    "air_quality": {"min": 0, "max": 500, "default": 250, "step": 0.1},
    "nitrogen": {"min": 20, "max": 120, "default": 70, "step": 0.1}
}

# Load last values or create with defaults
def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {k: v["default"] for k, v in SENSOR_RANGES.items()}

# Save current values
def save_state(state):
    STATE_FILE.write_text(json.dumps(state))

# Initialize session state for the sensors
if "sensor_values" not in st.session_state:
    st.session_state.sensor_values = load_state()

# Create columns for sensors
col1, col2 = st.columns(2)

with col1:
    st.subheader("Environmental Sensors")
    # Temperature, Humidity
    new_temp = st.slider(
        "Temperature (°C)",
        min_value=SENSOR_RANGES["temp"]["min"],
        max_value=SENSOR_RANGES["temp"]["max"],
        value=st.session_state.sensor_values["temp"],
        step=SENSOR_RANGES["temp"]["step"],
        key="temp_slider"
    )
    
    new_humidity = st.slider(
        "Humidity (%)",
        min_value=SENSOR_RANGES["humidity"]["min"],
        max_value=SENSOR_RANGES["humidity"]["max"],
        value=st.session_state.sensor_values["humidity"],
        step=SENSOR_RANGES["humidity"]["step"],
        key="humidity_slider"
    )

with col2:
    st.subheader("Soil Sensors")
    # Moisture, Nitrogen, Air Quality
    new_moisture = st.slider(
        "Soil Moisture (%)",
        min_value=SENSOR_RANGES["moisture"]["min"],
        max_value=SENSOR_RANGES["moisture"]["max"],
        value=st.session_state.sensor_values["moisture"],
        step=SENSOR_RANGES["moisture"]["step"],
        key="moisture_slider"
    )
    
    new_nitrogen = st.slider(
        "Nitrogen Level (ppm)",
        min_value=SENSOR_RANGES["nitrogen"]["min"],
        max_value=SENSOR_RANGES["nitrogen"]["max"],
        value=st.session_state.sensor_values["nitrogen"],
        step=SENSOR_RANGES["nitrogen"]["step"],
        key="nitrogen_slider"
    )
    
    new_air_quality = st.slider(
        "Soil Air Quality",
        min_value=SENSOR_RANGES["air_quality"]["min"],
        max_value=SENSOR_RANGES["air_quality"]["max"],
        value=st.session_state.sensor_values["air_quality"],
        step=SENSOR_RANGES["air_quality"]["step"],
        key="air_quality_slider"
    )

# Update state if any value changed
new_values = {
    "moisture": new_moisture,
    "humidity": new_humidity,
    "temp": new_temp,
    "air_quality": new_air_quality,
    "nitrogen": new_nitrogen
}

if new_values != st.session_state.sensor_values:
    st.session_state.sensor_values = new_values
    save_state(new_values)
    st.success("✅ Sensor values updated! The simulator will use these values.")