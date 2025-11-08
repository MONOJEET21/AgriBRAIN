import streamlit as st
import pandas as pd
import json
from pathlib import Path
import time
from datetime import datetime, timezone
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import serial
import os
from collections import deque
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="AgriBrain Live Arduino Dashboard",
    layout="wide",
    page_icon="🌱"
)

# Initialize connection state
if 'arduino_connected' not in st.session_state:
    st.session_state.arduino_connected = False

if 'data_buffer' not in st.session_state:
    # Keep last 100 readings in memory
    st.session_state.data_buffer = deque(maxlen=100)

# Arduino connection settings
ARDUINO_PORT = os.getenv('ARDUINO_PORT', 'COM3')
BAUD_RATE = int(os.getenv('BAUD_RATE', '9600'))

# Title and description
st.title("🌱 AgriBrain Live Arduino Monitoring")

# Arduino connection status and controls
with st.sidebar:
    st.header("Arduino Connection")
    if not st.session_state.arduino_connected:
        port = st.text_input("Arduino Port", ARDUINO_PORT)
        baud = st.number_input("Baud Rate", value=BAUD_RATE)
        if st.button("Connect to Arduino"):
            try:
                # Try to establish connection
                ser = serial.Serial(port, baud, timeout=1)
                st.session_state.serial = ser
                st.session_state.arduino_connected = True
                st.success("Connected to Arduino!")
                time.sleep(1)  # Let Arduino reset
                st.rerun()
            except Exception as e:
                st.error(f"Failed to connect: {str(e)}")
    else:
        st.success("✅ Connected to Arduino")
        if st.button("Disconnect"):
            if hasattr(st.session_state, 'serial'):
                st.session_state.serial.close()
            st.session_state.arduino_connected = False
            st.rerun()

# Main dashboard area
if st.session_state.arduino_connected:
    try:
        # Read data from Arduino
        if st.session_state.serial.in_waiting:
            line = st.session_state.serial.readline().decode('utf-8').strip()
            try:
                # Try to parse as JSON first
                if line.startswith("{"):
                    data = json.loads(line)
                    # Convert Arduino's JSON format to our format
                    if "temp_c" in data:
                        data = {
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                            "temp": data["temp_c"],
                            "humidity": data["hum_pct"],
                            "moisture": data["soil_pct"],
                            "air_quality": data["mq_raw"]
                        }
                    else:
                        data = None
                else:
                    data = None
            except Exception as e:
                print(f"Error parsing data: {e}")
                data = None

            if data:
                if isinstance(data, dict) and 'timestamp' not in data:
                    data['timestamp'] = datetime.now(timezone.utc).isoformat()
                st.session_state.data_buffer.append(data)

        # Convert buffer to DataFrame
        df = pd.DataFrame(list(st.session_state.data_buffer))
        
        if not df.empty:
            # Create metrics
            col1, col2, col3 = st.columns(3)
            
            if 'temp' in df.columns:
                with col1:
                    current_temp = df['temp'].iloc[-1]
                    delta_temp = current_temp - df['temp'].iloc[-2] if len(df) > 1 else None
                    st.metric(
                        "Temperature",
                        f"{current_temp:.1f}°C",
                        f"{delta_temp:.1f}°C" if delta_temp is not None else None
                    )
            
            if 'moisture' in df.columns:
                with col2:
                    current_moisture = df['moisture'].iloc[-1]
                    delta_moisture = current_moisture - df['moisture'].iloc[-2] if len(df) > 1 else None
                    st.metric(
                        "Soil Moisture",
                        f"{current_moisture:.1f}%",
                        f"{delta_moisture:.1f}%" if delta_moisture is not None else None
                    )
            
            if 'nitrogen' in df.columns:
                with col3:
                    current_nitrogen = df['nitrogen'].iloc[-1]
                    delta_nitrogen = current_nitrogen - df['nitrogen'].iloc[-2] if len(df) > 1 else None
                    st.metric(
                        "Nitrogen Level",
                        f"{current_nitrogen:.1f} ppm",
                        f"{delta_nitrogen:.1f} ppm" if delta_nitrogen is not None else None
                    )

            # Create time series plots
            fig = make_subplots(
                rows=2, 
                cols=2,
                subplot_titles=("Temperature Over Time", "Soil Moisture Over Time", 
                              "Nitrogen Levels Over Time", "Environmental Overview")
            )

            # Add timestamp column if missing
            if 'timestamp' not in df.columns:
                df['timestamp'] = pd.date_range(end=datetime.now(), periods=len(df), freq='S')

            # Add individual line plots for available sensors
            if 'temp' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['temp'], name="Temperature",
                              line=dict(color='red')),
                    row=1, col=1
                )

            if 'moisture' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['moisture'], name="Moisture",
                              line=dict(color='blue')),
                    row=1, col=2
                )

            if 'nitrogen' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['nitrogen'], name="Nitrogen",
                              line=dict(color='green')),
                    row=2, col=1
                )

            # Add combined plot
            if 'temp' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['temp'], name="Temperature",
                              line=dict(color='red', dash='dot')),
                    row=2, col=2
                )
            if 'moisture' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['moisture'], name="Moisture",
                              line=dict(color='blue', dash='dot')),
                    row=2, col=2
                )
            if 'nitrogen' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df['timestamp'], y=df['nitrogen'], name="Nitrogen",
                              line=dict(color='green', dash='dot')),
                    row=2, col=2
                )

            # Update layout
            fig.update_layout(
                height=800,
                title_text="Live Sensor Data",
                showlegend=True
            )

            # Show the plot
            st.plotly_chart(fig, width='stretch')

            # Show recent raw data in expandable section
            with st.expander("View Recent Raw Data"):
                st.dataframe(
                    df.set_index('timestamp').sort_index(ascending=False),
                    width='stretch'
                )

    except Exception as e:
        st.error(f"Error reading from Arduino: {str(e)}")
        st.session_state.arduino_connected = False
        if hasattr(st.session_state, 'serial'):
            st.session_state.serial.close()
        st.rerun()

    # Auto-refresh
    time.sleep(0.1)  # Small delay to prevent overwhelming the serial port
    st.rerun()

else:
    st.warning("Please connect to your Arduino using the sidebar controls.")