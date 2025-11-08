import streamlit as st
import pandas as pd
import json
from pathlib import Path
import time
from datetime import datetime, timezone
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configure page
st.set_page_config(
    page_title="AgriBrain Live Dashboard",
    layout="wide",
    page_icon="🌱"
)

# File paths
NDJSON_FILE = Path("arduino_output.ndjson")

# Function to load recent data
@st.cache_data(ttl=1)  # Cache for 1 second
def load_recent_data(n_rows=100):
    data = []
    if NDJSON_FILE.exists():
        with NDJSON_FILE.open() as f:
            # Read last n lines
            lines = f.readlines()[-n_rows:]
            for line in lines:
                try:
                    entry = json.loads(line)
                    # Convert timestamp to datetime
                    entry['timestamp'] = pd.to_datetime(entry['timestamp'])
                    # Flatten the parsed data
                    entry.update(entry['parsed'])
                    del entry['parsed']
                    data.append(entry)
                except Exception as e:
                    continue
    return pd.DataFrame(data)

# Title and description
st.title("🌱 AgriBrain Live Monitoring Dashboard")
st.markdown("""
This dashboard shows real-time sensor data from your agricultural monitoring system.
Updates automatically every second.
""")

# Load the most recent data
df = load_recent_data()

if not df.empty:
    # Create two rows of metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Temperature",
            f"{df['temp'].iloc[-1]:.1f}°C",
            f"{df['temp'].iloc[-1] - df['temp'].iloc[-2]:.1f}°C"
        )
        
    with col2:
        st.metric(
            "Soil Moisture",
            f"{df['moisture'].iloc[-1]:.1f}%",
            f"{df['moisture'].iloc[-1] - df['moisture'].iloc[-2]:.1f}%"
        )
        
    with col3:
        st.metric(
            "Nitrogen Level",
            f"{df['nitrogen'].iloc[-1]:.1f} ppm",
            f"{df['nitrogen'].iloc[-1] - df['nitrogen'].iloc[-2]:.1f} ppm"
        )

    # Create multi-line chart for all sensors
    fig = make_subplots(
        rows=2, 
        cols=2,
        subplot_titles=("Temperature Over Time", "Soil Moisture Over Time", 
                       "Nitrogen Levels Over Time", "Environmental Overview")
    )

    # Add individual line plots
    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['temp'], name="Temperature",
                  line=dict(color='red')),
        row=1, col=1
    )

    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['moisture'], name="Moisture",
                  line=dict(color='blue')),
        row=1, col=2
    )

    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['nitrogen'], name="Nitrogen",
                  line=dict(color='green')),
        row=2, col=1
    )

    # Add combined plot
    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['temp'], name="Temperature",
                  line=dict(color='red', dash='dot')),
        row=2, col=2
    )
    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['moisture'], name="Moisture",
                  line=dict(color='blue', dash='dot')),
        row=2, col=2
    )
    fig.add_trace(
        go.Scatter(x=df['timestamp'], y=df['nitrogen'], name="Nitrogen",
                  line=dict(color='green', dash='dot')),
        row=2, col=2
    )

    # Update layout
    fig.update_layout(
        height=800,
        title_text="Sensor Data Time Series",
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

    # Auto-refresh setup
    time.sleep(1)  # Wait 1 second
    st.rerun()  # Rerun the app to get new data

else:
    st.warning("No data available yet. Please ensure the Arduino simulator or device is running and writing to arduino_output.ndjson")