# agri_brain_frontend.py

import streamlit as st
import plotly.graph_objects as go
# Try to import a backend agent class. If it's not available, provide a
# lightweight fallback so the frontend can run for testing.
try:
    # preferred location may be src.main or main depending on how backend is run
    from src.main import AgriBrainAgent  # type: ignore
except Exception:
    try:
        from main import AgriBrainAgent  # type: ignore
    except Exception:
        class AgriBrainAgent:
            def generate_recommendation(self, farmer_context, sensor_data):
                # Simple deterministic recommendation for testing the UI
                moisture = sensor_data.get('moisture')
                temp = sensor_data.get('temp')
                nitrogen = sensor_data.get('nitrogen')
                advice = []
                if moisture is not None and moisture < 30:
                    advice.append('Irrigate: soil moisture is low.')
                if temp is not None and temp > 35:
                    advice.append('Shade or water: high temperature.')
                if nitrogen is not None and nitrogen < 50:
                    advice.append('Apply nitrogen-rich fertilizer.')
                if not advice:
                    advice = ['Conditions look good — monitor regularly.']
                return "\n".join(advice)
import pandas as pd
import threading
import time
import json
from pathlib import Path
from datetime import datetime, timezone

# session state for Arduino tailing
if 'arduino_thread' not in st.session_state:
    st.session_state.arduino_thread = None
if 'arduino_stop' not in st.session_state:
    st.session_state.arduino_stop = False
if 'arduino_latest' not in st.session_state:
    st.session_state.arduino_latest = {}
if 'backend_thread' not in st.session_state:
    st.session_state.backend_thread = None
if 'backend_stop' not in st.session_state:
    st.session_state.backend_stop = False
if 'arduino_history' not in st.session_state:
    # keep a rolling history of the last N records for charting
    st.session_state.arduino_history = []

# ---------------------
# PAGE CONFIGURATION
# ---------------------
st.set_page_config(page_title="🌾 AgriBrain Web Dashboard", layout="wide")

st.title("🌾 AgriBrain - Smart Farming Advisor")
st.markdown("""
An intelligent agricultural assistant that provides actionable recommendations 
by analyzing soil and weather data.
""")

# ---------------------
# SIDEBAR INPUT
# ---------------------
st.sidebar.header("🌱 Input Farm Details")

location = st.sidebar.text_input("Farm Location", "Ramgarh, Rajasthan")
crop = st.sidebar.text_input("Crop Type", "Paddy Rice")
soil = st.sidebar.text_input("Soil Type", "Clay Loam")

st.sidebar.header("🌡 Sensor Data Input")

# Choose data source: Manual sliders or live Arduino via NDJSON file
data_source = st.sidebar.radio("Sensor source", options=["Manual", "Arduino (ndjson)", "Backend API"])
ndjson_path = st.sidebar.text_input("NDJSON file path", value="arduino_output.ndjson")
api_url = st.sidebar.text_input("Backend API URL", value="http://localhost:8000/arduino-data")


def ndjson_tail(path):
    p = Path(path)
    # wait for file to exist
    while not p.exists() and not st.session_state.get('arduino_stop', False):
        time.sleep(0.5)
    if not p.exists():
        return
    with p.open('r', encoding='utf-8') as fh:
        fh.seek(0, 2)
        while not st.session_state.get('arduino_stop', False):
            line = fh.readline()
            if not line:
                time.sleep(0.1)
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            # normalize record to fields we expect
            if isinstance(rec.get('parsed'), dict):
                st.session_state['arduino_latest'] = rec['parsed']
                # append to history
                try:
                    entry = dict(rec['parsed'])
                    entry['_ts'] = rec.get('timestamp') or datetime.now(timezone.utc).isoformat()
                    st.session_state.arduino_history.append(entry)
                    # limit history size
                    if len(st.session_state.arduino_history) > 240:
                        st.session_state.arduino_history = st.session_state.arduino_history[-240:]
                except Exception:
                    pass
            elif rec.get('value') is not None:
                st.session_state['arduino_latest'] = {'value': rec['value']}
            else:
                raw = rec.get('raw', '')
                parts = [p.strip() for p in raw.split(',') if p.strip()]
                if len(parts) >= 3:
                    try:
                        st.session_state['arduino_latest'] = {
                            'moisture': float(parts[0]),
                            'temp': float(parts[1]),
                            'nitrogen': float(parts[2])
                        }
                    except Exception:
                        st.session_state['arduino_latest'] = {'raw': raw}
                else:
                    st.session_state['arduino_latest'] = {'raw': raw}


# Connect / disconnect controls for Arduino source
if data_source == 'Arduino (ndjson)':
    col_a, col_b = st.sidebar.columns([2, 1])
    with col_a:
        connect = st.button("Connect Arduino")
    with col_b:
        disconnect = st.button("Disconnect")

    if connect and (st.session_state.arduino_thread is None or not st.session_state.arduino_thread.is_alive()):
        st.session_state.arduino_stop = False
        t = threading.Thread(target=ndjson_tail, args=(ndjson_path,), daemon=True)
        st.session_state.arduino_thread = t
        t.start()
        st.sidebar.success(f"Tailing {ndjson_path}")

    if disconnect:
        st.session_state.arduino_stop = True
        st.session_state.arduino_thread = None
        st.sidebar.info("Disconnected")

# Connect / disconnect controls for Backend API polling
if data_source == 'Backend API':
    col_b1, col_b2 = st.sidebar.columns([2, 1])
    with col_b1:
        backend_connect = st.button("Connect Backend")
    with col_b2:
        backend_disconnect = st.button("Disconnect Backend")

    def backend_poll(url: str):
        # poll the backend endpoint and update session state
        try:
            import requests
        except Exception:
            requests = None
        while not st.session_state.get('backend_stop', False):
            try:
                if requests:
                    r = requests.get(url, timeout=2)
                    if r.status_code == 200:
                        data = r.json()
                    else:
                        data = None
                else:
                    # fallback to urllib
                    from urllib.request import urlopen
                    import json as _json
                    with urlopen(url, timeout=2) as fh:
                        data = _json.load(fh)
            except Exception:
                data = None

            if isinstance(data, dict):
                # backend may return the raw JSON or a nested 'parsed' field
                parsed = data.get('parsed') if data.get('parsed') is not None else data
                st.session_state['arduino_latest'] = parsed
                # append to history
                try:
                    entry = dict(parsed)
                    entry['_ts'] = data.get('timestamp') or datetime.now(timezone.utc).isoformat()
                    st.session_state.arduino_history.append(entry)
                    if len(st.session_state.arduino_history) > 240:
                        st.session_state.arduino_history = st.session_state.arduino_history[-240:]
                except Exception:
                    pass

            time.sleep(1)

    if backend_connect and (st.session_state.backend_thread is None or not st.session_state.backend_thread.is_alive()):
        st.session_state.backend_stop = False
        bt = threading.Thread(target=backend_poll, args=(api_url,), daemon=True)
        st.session_state.backend_thread = bt
        bt.start()
        st.sidebar.success(f"Polling backend at {api_url}")

    if backend_disconnect:
        st.session_state.backend_stop = True
        st.session_state.backend_thread = None
        st.sidebar.info("Backend polling stopped")

# Sensor values: if Arduino source is selected and data exists, use it; otherwise use manual sliders
if data_source == 'Arduino (ndjson)':
    latest = st.session_state.get('arduino_latest', {}) or {}
    moisture = latest.get('moisture', latest.get('value', 15))
    humidity = latest.get('humidity', latest.get('h', 50))
    temperature = latest.get('temp', latest.get('temperature', 34))
    air_quality = latest.get('air_quality', latest.get('aq', 50))
    nitrogen = latest.get('nitrogen', latest.get('n', 45))
    st.sidebar.markdown(f"**Live sensor preview:** {json.dumps(latest)}")
else:
    moisture = st.sidebar.slider("Soil Moisture (%)", 0, 100, 15)
    humidity = st.sidebar.slider("Humidity (%)", 0, 100, 50)
    temperature = st.sidebar.slider("Temperature (°C)", -10, 60, 34)
    air_quality = st.sidebar.slider("Air Quality (AQI)", 0, 500, 50)
    nitrogen = st.sidebar.slider("Nitrogen (ppm)", 0, 500, 45)

generate_btn = st.sidebar.button("🔍 Generate AI Recommendation")

# ---------------------
# MAIN PAGE VISUALS
# ---------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("🌦 Current Sensor Overview")
    # Top-line metrics
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Soil Moisture (%)", f"{moisture}")
    m2.metric("Humidity (%)", f"{humidity}")
    m3.metric("Temperature (°C)", f"{temperature}")
    m4.metric("Air Quality (AQI)", f"{air_quality}")
    m5.metric("Nitrogen (ppm)", f"{nitrogen}")

    # Tabbed view: table / raw JSON / live chart
    tab_table, tab_raw, tab_live = st.tabs(["Table", "Raw JSON", "Live Chart"])

    with tab_table:
        df = pd.DataFrame({
            "Parameter": ["Soil Moisture (%)", "Humidity (%)", "Temperature (°C)", "Air Quality (AQI)", "Nitrogen (ppm)"],
            "Value": [moisture, humidity, temperature, air_quality, nitrogen]
        })
    st.dataframe(df, width='stretch')

    with tab_raw:
        latest = st.session_state.get('arduino_latest', {}) or {}
        st.subheader("Live sensor preview (raw)")
        st.json(latest)

    with tab_live:
        # Live line chart from session history (if available), else show radar
        hist = st.session_state.get('arduino_history', []) or []
        if hist:
            try:
                hdf = pd.DataFrame(hist)
                if '_ts' in hdf.columns:
                    hdf['_ts'] = pd.to_datetime(hdf['_ts'])
                    hdf = hdf.set_index('_ts')
                # ensure numeric columns exist
                for col in ['moisture', 'humidity', 'temp', 'air_quality', 'nitrogen']:
                    if col not in hdf.columns:
                        hdf[col] = None

                fig_live = go.Figure()
                fig_live.add_trace(go.Scatter(x=hdf.index, y=hdf['moisture'], mode='lines', name='Moisture'))
                if 'humidity' in hdf.columns:
                    fig_live.add_trace(go.Scatter(x=hdf.index, y=hdf['humidity'], mode='lines', name='Humidity'))
                fig_live.add_trace(go.Scatter(x=hdf.index, y=hdf['temp'], mode='lines', name='Temperature'))
                if 'air_quality' in hdf.columns:
                    fig_live.add_trace(go.Scatter(x=hdf.index, y=hdf['air_quality'], mode='lines', name='Air Quality'))
                fig_live.add_trace(go.Scatter(x=hdf.index, y=hdf['nitrogen'], mode='lines', name='Nitrogen'))
                fig_live.update_layout(title='Live sensor history', xaxis_title='Time', yaxis_title='Value')
                st.plotly_chart(fig_live, width='stretch')
            except Exception:
                st.info("Unable to render live history chart")
        else:
            # Fallback radar chart when no live history
            fig = go.Figure()
            categories = ["Soil Moisture", "Humidity", "Temperature", "Air Quality", "Nitrogen"]
            fig.add_trace(go.Scatterpolar(
                r=[moisture, humidity, temperature, air_quality, nitrogen],
                theta=categories,
                fill='toself',
                name='Current Sensor Levels'
            ))
            max_radial = max(100, air_quality, nitrogen)
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, max_radial])),
                showlegend=False,
                title="🌾 Sensor Data Visualization"
            )
            st.plotly_chart(fig, width='stretch')

with col2:
    st.subheader("🧠 AgriBrain Recommendation")

    if generate_btn:
        with st.spinner("Analyzing data and generating recommendation... ⏳"):
            try:
                # Initialize your backend agent
                agri_agent = AgriBrainAgent()

                farmer_context = {"location": location, "crop": crop, "soil": soil}
                sensor_data = {"moisture": moisture, "humidity": humidity, "temp": temperature, "air_quality": air_quality, "nitrogen": nitrogen}

                result = agri_agent.generate_recommendation(farmer_context, sensor_data)

                st.success("✅ Recommendation Generated Successfully!")
                st.markdown("### 💬 AI Suggestion:")
                st.write(result)

            except Exception as e:
                st.error(f"❌ Error: {e}")
    else:
        st.info("Please input your data on the left and click *'Generate AI Recommendation'*")

# ---------------------
# HISTORICAL CHARTS SECTION (OPTIONAL)
# ---------------------
st.markdown("---")
st.header("📊 Historical Data Simulation")

st.markdown("Visualize how your soil and temperature have changed over time.")

time_data = pd.date_range("2025-10-01", periods=7, freq="D")
moisture_data = [15, 18, 22, 25, 19, 16, 14]
temp_data = [33, 34, 35, 36, 35, 34, 33]

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=time_data, y=moisture_data, mode='lines+markers', name='Moisture (%)'))
fig2.add_trace(go.Scatter(x=time_data, y=temp_data, mode='lines+markers', name='Temperature (°C)'))
fig2.update_layout(title="📈 7-Day Sensor Trend", xaxis_title="Date", yaxis_title="Reading")
st.plotly_chart(fig2, width='stretch')