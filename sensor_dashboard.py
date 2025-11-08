import streamlit as st
import serial
import serial.tools.list_ports
import json
import time
from datetime import datetime, timedelta
import plotly.graph_objects as go
import pywhatkit
import requests
from plotly.subplots import make_subplots
import pandas as pd
import os
from twilio.rest import Client

# Page configuration
st.set_page_config(
    page_title="AgriBrain Sensor Dashboard",
    page_icon="🌱",
    layout="wide"
)

# Custom CSS styling
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(to bottom right, #1a1a2e, #16213e);
        color: #ffffff;
    }
    .metric-card {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1), 0 1px 3px rgba(0, 0, 0, 0.1);
        margin: 10px 0;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        margin: 10px 0;
        color: #ffffff;
    }
    .status-normal {
        color: #4ade80;
        font-weight: bold;
    }
    .status-warning {
        color: #fbbf24;
        font-weight: bold;
    }
    .status-danger {
        color: #f87171;
        font-weight: bold;
    }
    .chart-container {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
    }
    .dashboard-title {
        text-align: center;
        color: #ffffff;
        padding: 20px;
        font-size: 42px;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
    }
    .section-header {
        color: #ffffff;
        padding: 10px 0;
        font-size: 24px;
        font-weight: bold;
    }
    /* Additional styles for better contrast */
    .stMarkdown {
        color: #ffffff !important;
    }
    .element-container {
        color: #ffffff;
    }
    /* Style Streamlit's default elements */
    .css-1d391kg, .css-1p1nwyz {
        background-color: rgba(255, 255, 255, 0.1) !important;
    }
    .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.1) !important;
        color: #ffffff !important;
    }
    .stButton > button {
        background-color: #3b82f6 !important;
        color: #ffffff !important;
    }
    .stButton > button:hover {
        background-color: #2563eb !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data_buffer' not in st.session_state:
    st.session_state.data_buffer = []
if 'connected' not in st.session_state:
    st.session_state.connected = False
if 'serial_connection' not in st.session_state:
    st.session_state.serial_connection = None
if 'use_ai' not in st.session_state:
    st.session_state.use_ai = False
if 'last_whatsapp_sent' not in st.session_state:
    st.session_state.last_whatsapp_sent = datetime.now()
if 'whatsapp_number' not in st.session_state:
    st.session_state.whatsapp_number = ""
if 'enable_whatsapp' not in st.session_state:
    st.session_state.enable_whatsapp = False
if 'weather_city' not in st.session_state:
    st.session_state.weather_city = ""
if 'weather_api_key' not in st.session_state:
    st.session_state.weather_api_key = ""
if 'last_weather_fetch' not in st.session_state:
    st.session_state.last_weather_fetch = datetime.fromtimestamp(0)
if 'cached_weather' not in st.session_state:
    st.session_state.cached_weather = None

# Load secrets from environment (preferred). These can be overridden in the UI if needed.
if 'twilio_account_sid' not in st.session_state:
    st.session_state.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID', '')
if 'twilio_auth_token' not in st.session_state:
    st.session_state.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN', '')
if 'twilio_phone_number' not in st.session_state:
    st.session_state.twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER', '')
if 'openai_api_key' not in st.session_state:
    st.session_state.openai_api_key = os.getenv('OPENAI_API_KEY', '')
# Ensure the runtime environment has OPENAI_API_KEY for GPTHandler when provided
if st.session_state.openai_api_key:
    os.environ['OPENAI_API_KEY'] = st.session_state.openai_api_key

def get_weather_data(location: str = "Delhi") -> dict:
    """Fetch weather data from OpenWeather API"""
    api_key = "b71d92ccf29230fa6cc7aa0e783d35e3"
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    try:
        params = {
            'q': location,
            'appid': api_key,
            'units': 'metric'  # For Celsius
        }
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        weather_data = response.json()
        
        return {
            'temp': weather_data['main']['temp'],
            'humidity': weather_data['main']['humidity'],
            'description': weather_data['weather'][0]['description'],
            'wind_speed': weather_data['wind']['speed'],
            'pressure': weather_data['main']['pressure']
        }
    except Exception as e:
        st.error(f"Error fetching weather data: {str(e)}")
        return None

def combine_sensor_and_weather_data(sensor_data: dict, weather_data: dict) -> dict:
    """Combine Arduino sensor data with weather API data"""
    if not weather_data:
        return sensor_data
        
    return {
        **sensor_data,
        'weather_temp': weather_data['temp'],
        'weather_humidity': weather_data['humidity'],
        'weather_description': weather_data['description'],
        'weather_wind_speed': weather_data['wind_speed'],
        'weather_pressure': weather_data['pressure']
    }

def format_whatsapp_message(data: dict) -> str:
    """Format sensor data for WhatsApp message"""
    temp = data.get('temperature', data.get('temp_c', 0))
    humidity = data.get('humidity', data.get('hum_pct', 0))
    soil = data.get('soil_moisture', data.get('soil_pct', 0))
    air = data.get('air_quality', data.get('mq_raw', 0))
    
    # Format with emojis and status indicators
    message = "🌱 AgriBrain Sensor Update:\n\n"
    message += f"🌡️ Temperature: {temp:.1f}°C → {'Normal ✅' if 20 <= temp <= 30 else 'Warning ⚠️'}\n"
    message += f"💧 Humidity: {humidity:.1f}% → {'Normal ✅' if 30 <= humidity <= 70 else 'Warning ⚠️'}\n"
    message += f"🌿 Soil Moisture: {soil:.1f}% → {'Optimal ✅' if 30 <= soil <= 70 else 'Warning ⚠️'}\n"
    
    # Air quality status
    air_status = "Excellent 🌿" if air < 50 else "Good ✅" if air < 100 else "Moderate ⚠️" if air < 200 else "Poor ❌"
    message += f"🌬️ Air Quality: {air:.0f} → {air_status}\n"
    
    # Add suggestion if enabled
    if st.session_state.use_ai:
        suggestion = generate_rule_based_suggestion(data)
        if suggestion:
            message += f"\n💡 Suggestion:\n{suggestion}"
    
    # Include cached weather if available
    weather = st.session_state.get('cached_weather')
    if weather:
        try:
            w_desc = weather.get('description', '')
            w_temp = weather.get('temp')
            w_hum = weather.get('humidity')
            message += f"\n\n🌤️ Weather ({st.session_state.weather_city}): {w_desc.capitalize()} | {w_temp:.1f}°C | Humidity: {w_hum}%"
        except Exception:
            # ignore formatting errors
            pass
    
    return message

def fetch_weather(city: str, api_key: str) -> dict | None:
    """Fetch current weather for a city using OpenWeatherMap API. Returns a simple dict or None on failure."""
    if not city or not api_key:
        return None
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": api_key, "units": "metric"}
        resp = requests.get(url, params=params, timeout=8)
        resp.raise_for_status()
        j = resp.json()
        weather = {
            'temp': j.get('main', {}).get('temp'),
            'humidity': j.get('main', {}).get('humidity'),
            'description': j.get('weather', [{}])[0].get('description', ''),
            'wind_m_s': j.get('wind', {}).get('speed', 0)
        }
        # convert wind to km/h
        if weather['wind_m_s'] is not None:
            weather['wind_kmh'] = weather['wind_m_s'] * 3.6
        else:
            weather['wind_kmh'] = None
        return weather
    except Exception:
        return None

def send_whatsapp_message(message: str, to_number: str) -> bool:
    """Send WhatsApp message using Twilio Python client.

    Reads credentials from session state and sends the message via the
    Twilio REST client. Returns True on success.
    """
    try:
        sid = st.session_state.get('twilio_account_sid')
        token = st.session_state.get('twilio_auth_token')
        twilio_from = st.session_state.get('twilio_phone_number')

        if not all([sid, token, twilio_from]):
            st.warning('Twilio credentials not fully configured in the sidebar.')
            return False

        client = Client(sid, token)
        msg = client.messages.create(
            from_=f'whatsapp:{twilio_from}',
            to=f'whatsapp:{to_number}',
            body=message
        )

        if getattr(msg, 'sid', None):
            return True
        st.error('Failed to send message (no SID returned)')
        return False
    except Exception as e:
        st.error(f'Error sending WhatsApp message: {e}')
        return False

def send_whatsapp_update(data: dict):
    """Send WhatsApp update if 30 seconds have passed since last message"""
    now = datetime.now()
    if (now - st.session_state.last_whatsapp_sent).total_seconds() >= 300:  # 5 minutes = 300 seconds
        try:
            # Refresh weather cache if we have credentials and it's been >10 minutes
            if st.session_state.weather_city and st.session_state.weather_api_key:
                if (now - st.session_state.last_weather_fetch).total_seconds() >= 600:
                    w = fetch_weather(st.session_state.weather_city, st.session_state.weather_api_key)
                    if w:
                        st.session_state.cached_weather = w
                        st.session_state.last_weather_fetch = now

            message = format_whatsapp_message(data)
            # Always include a concise suggestion in the WhatsApp update
            try:
                # Prefer AI-generated suggestion if enabled
                if st.session_state.get('use_ai'):
                    try:
                        from src.gpt_handler import GPTHandler
                        gpt = GPTHandler()
                        processed = gpt.process_data(data)
                        analysis = processed.get('analysis') if isinstance(processed, dict) else None
                        if analysis:
                            message += f"\n\n🤖 AI Suggestion:\n{analysis}"
                        else:
                            # Fallback to rule-based
                            suggestion = generate_suggestion(data)
                            if suggestion:
                                message += f"\n\n💡 Suggestion:\n{suggestion}"
                    except Exception as e:
                        # If AI fails, fall back to rule-based suggestion
                        suggestion = generate_suggestion(data)
                        if suggestion:
                            message += f"\n\n💡 Suggestion:\n{suggestion}"
                else:
                    suggestion = generate_suggestion(data)
                    if suggestion:
                        message += f"\n\n💡 Suggestion:\n{suggestion}"
            except Exception:
                pass

            # Send to the configured number using Twilio client
            number = st.session_state.whatsapp_number
            if number:
                # Normalize number: ensure leading '+' and digits only
                if not number.startswith('+'):
                    number = '+91' + number  # default to India if user omitted
                normalized = '+' + ''.join(filter(str.isdigit, number))
                sent = send_whatsapp_message(message, normalized)
                if sent:
                    st.session_state.last_whatsapp_sent = now
        except Exception as e:
            st.error(f"Failed to send WhatsApp update: {str(e)}")

def connect_to_port(port, baud_rate):
    """Attempt to connect to the specified port"""
    try:
        if st.session_state.serial_connection is not None:
            st.session_state.serial_connection.close()
            
        conn = serial.Serial(port, baud_rate, timeout=1)
        if not conn.is_open:
            conn.open()
            
        st.session_state.serial_connection = conn
        st.session_state.connected = True
        return True
        
    except serial.SerialException as e:
        if "PermissionError" in str(e):
            st.error("❌ Permission denied. Please check if another program is using the port.")
        else:
            st.error(f"❌ Connection error: {str(e)}")
        return False
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        return False

def read_sensor_data():
    """Read and parse sensor data from Arduino"""
    if not st.session_state.connected or st.session_state.serial_connection is None:
        return None
    
    try:
        if st.session_state.serial_connection.in_waiting:
            line = st.session_state.serial_connection.readline().decode('utf-8').strip()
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
                        st.warning(f"📛 Could not parse data: {line}")
                        return None
    except Exception as e:
        st.error(f"❌ Error reading data: {str(e)}")
        st.session_state.connected = False
        if st.session_state.serial_connection:
            st.session_state.serial_connection.close()
        st.session_state.serial_connection = None
    return None

def display_sensor_values(data):
    """Display current sensor values with icons and status"""
    # Fetch weather data
    weather_data = get_weather_data()
    if weather_data:
        data = combine_sensor_and_weather_data(data, weather_data)
    
    # Dashboard Title
    st.markdown('<h1 class="dashboard-title">🌱 AgriBrain Smart Agriculture Dashboard</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Temperature and Humidity (DHT11)
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<h2 class="section-header">🌡️ Temperature & Humidity</h2>', unsafe_allow_html=True)
        
        temp = data.get('temperature', data.get('temp_c', 0))
        humidity = data.get('humidity', data.get('hum_pct', 0))
        
        temp_class = "status-normal" if 20 <= temp <= 30 else "status-warning"
        humidity_class = "status-normal" if 30 <= humidity <= 70 else "status-warning"
        
        st.markdown(f"""
            <div class="metric-value">
                Temperature: {temp:.1f}°C
                <span class="{temp_class}">
                    {" ✓ Normal" if 20 <= temp <= 30 else " ⚠️ Warning"}
                </span>
            </div>
            <div class="metric-value">
                Humidity: {humidity:.1f}%
                <span class="{humidity_class}">
                    {" ✓ Normal" if 30 <= humidity <= 70 else " ⚠️ Warning"}
                </span>
            </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        # Soil Moisture and Air Quality
        st.markdown("### 🌱 Soil & Air")
        soil = data.get('soil_moisture', data.get('soil_pct', 0))
        air = data.get('air_quality', data.get('mq_raw', 0))
        
        soil_status = "Optimal ✅" if 30 <= soil <= 70 else "Warning ⚠️"
        
        # Air quality thresholds for MQ-135
        if air < 50:
            air_status = "Excellent 🌿"
        elif air < 100:
            air_status = "Good ✅"
        elif air < 200:
            air_status = "Moderate ⚠️"
        else:
            air_status = "Poor ❌"
        
        st.markdown(f"Soil Moisture: **{soil:.1f}%** → {soil_status}")
        st.markdown(f"Air Quality: **{air:.0f}** → {air_status}")
    
    with col3:
        # Weather Information
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<h2 class="section-header">☁️ Weather Conditions</h2>', unsafe_allow_html=True)
        if 'weather_temp' in data:
            weather_temp = data['weather_temp']
            weather_temp_class = "status-normal" if 15 <= weather_temp <= 30 else "status-warning"
            
            st.markdown(f"""
                <div class="metric-value">
                    Outside Temperature: {data['weather_temp']:.1f}°C
                    <span class="{weather_temp_class}">
                        {" ✓ Normal" if 15 <= weather_temp <= 30 else " ⚠️ Warning"}
                    </span>
                </div>
                <div class="metric-value">
                    Outside Humidity: {data['weather_humidity']}%
                </div>
                <div class="metric-value">
                    Conditions: {data['weather_description'].title()}
                </div>
                <div class="metric-value">
                    Wind Speed: {data['weather_wind_speed']} m/s
                </div>
                <div class="metric-value">
                    Pressure: {data['weather_pressure']} hPa
                </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def create_interactive_charts(data_buffer):
    """Create interactive charts for sensor data visualization"""
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<h2 class="section-header">📊 Sensor Data Trends</h2>', unsafe_allow_html=True)
    
    # Prepare data for plotting
    times = [datetime.fromisoformat(d['timestamp']) for d in data_buffer]
    temps = [d.get('temperature', d.get('temp_c', 0)) for d in data_buffer]
    hums = [d.get('humidity', d.get('hum_pct', 0)) for d in data_buffer]
    soils = [d.get('soil_moisture', d.get('soil_pct', 0)) for d in data_buffer]
    airs = [d.get('air_quality', d.get('mq_raw', 0)) for d in data_buffer]

    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Temperature (°C)', 'Humidity (%)', 
                       'Soil Moisture (%)', 'Air Quality'),
        vertical_spacing=0.15,
        horizontal_spacing=0.1
    )

    # Add traces with custom styling - using brighter colors for dark theme
    fig.add_trace(
        go.Scatter(x=times, y=temps, name='Temperature',
                  line=dict(color='#f97316', width=2.5), mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=hums, name='Humidity',
                  line=dict(color='#38bdf8', width=2.5), mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=1, col=2
    )
    fig.add_trace(
        go.Scatter(x=times, y=soils, name='Soil Moisture',
                  line=dict(color='#4ade80', width=2.5), mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=airs, name='Air Quality',
                  line=dict(color='#a78bfa', width=2.5), mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=2, col=2
    )

    # Update layout for dark theme
    fig.update_layout(
        height=600,
        showlegend=True,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=60, r=30, t=50, b=50),
        font=dict(color='#ffffff'),
        legend=dict(
            bgcolor='rgba(255,255,255,0.1)',
            bordercolor='rgba(255,255,255,0.2)',
            borderwidth=1,
            font=dict(color='#ffffff')
        )
    )

    # Update axes for dark theme
    fig.update_xaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='rgba(255,255,255,0.1)',
        linecolor='rgba(255,255,255,0.2)',
        tickfont=dict(color='#ffffff'),
        title_font=dict(color='#ffffff')
    )
    fig.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='rgba(255,255,255,0.1)',
        linecolor='rgba(255,255,255,0.2)',
        tickfont=dict(color='#ffffff'),
        title_font=dict(color='#ffffff')
    )

    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def generate_rule_based_suggestion(data: dict) -> str:
    """Return a short suggestion string based on simple rules."""
    suggestions = []
    temp = data.get('temperature') or data.get('temp_c') or data.get('temp')
    hum = data.get('humidity') or data.get('hum_pct') or data.get('hum')
    soil = data.get('soil_moisture') or data.get('soil_pct') or data.get('soil')
    air = data.get('air_quality') or data.get('mq_raw') or data.get('aq')

    if temp is not None:
        if temp < 18:
            suggestions.append('Temperature is low — consider frost protection or a heater if crops are sensitive.')
        elif temp > 35:
            suggestions.append('Temperature is high — provide shading or increase irrigation to cool plants.')
    if hum is not None:
        if hum < 30:
            suggestions.append('Humidity is low — consider misting or irrigation to raise relative humidity.')
        elif hum > 85:
            suggestions.append('Humidity is high — improve ventilation to reduce disease risk.')
    if soil is not None:
        if soil < 30:
            suggestions.append('Soil moisture is low — irrigate soon to avoid plant stress.')
        elif soil > 85:
            suggestions.append('Soil moisture is very high — check drainage to avoid root issues.')
    if air is not None:
        if air > 200:
            suggestions.append('Air quality is poor — reduce exposure and check nearby pollution sources.')

    if not suggestions:
        return 'Conditions look good — continue monitoring.'
    # Return up to 3 concise suggestions
    return ' '.join(suggestions[:3])


def generate_suggestion(data: dict) -> str:
    """Generate a suggestion based on sensor data using rule-based logic."""
    # Always use rule-based suggestions
    return generate_rule_based_suggestion(data)

def create_time_series_plot(data_buffer):
    """Create time series plots for all sensors"""
    if not data_buffer:
        return None
        
    # Normalize records to a consistent schema to avoid KeyError when keys vary
    rows = []
    for rec in data_buffer:
        r = {}
        # timestamp
        r['timestamp'] = rec.get('timestamp') or rec.get('time') or datetime.now().isoformat()
        # temperature
        r['temperature'] = rec.get('temperature') or rec.get('temp_c') or rec.get('temp') or None
        # humidity
        r['humidity'] = rec.get('humidity') or rec.get('hum_pct') or rec.get('hum') or None
        # soil moisture
        r['soil_moisture'] = rec.get('soil_moisture') or rec.get('soil_pct') or rec.get('soil') or None
        # air quality / mq sensor
        r['air_quality'] = rec.get('air_quality') or rec.get('mq_raw') or rec.get('aq') or None
        rows.append(r)

    df = pd.DataFrame(rows)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Temperature (°C)',
            'Humidity (%)',
            'Soil Moisture (%)',
            'Air Quality'
        )
    )
    
    # Add traces for each sensor
    # Add traces only for columns that exist and have non-null values
    if 'temperature' in df.columns and df['temperature'].notna().any():
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['temperature'], name='Temperature'), row=1, col=1)
    if 'humidity' in df.columns and df['humidity'].notna().any():
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['humidity'], name='Humidity'), row=1, col=2)
    if 'soil_moisture' in df.columns and df['soil_moisture'].notna().any():
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['soil_moisture'], name='Soil Moisture'), row=2, col=1)
    if 'air_quality' in df.columns and df['air_quality'].notna().any():
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['air_quality'], name='Air Quality'), row=2, col=2)
    
    # Update layout
    fig.update_layout(
        height=800,
        showlegend=True,
        title_text="Sensor Data Time Series"
    )
    return fig

def main():
    st.title('🌱 AgriBrain Sensor Dashboard')
    
    # Sidebar for connection settings
    with st.sidebar:
        st.header('⚙️ Settings')
        
        # WhatsApp Configuration
        st.subheader('� WhatsApp Updates')
        st.session_state.enable_whatsapp = st.checkbox('Enable WhatsApp Updates', value=st.session_state.enable_whatsapp, key='whatsapp_toggle')
        if st.session_state.enable_whatsapp:
            # Pre-fill with your WhatsApp number
            st.session_state.whatsapp_number = st.text_input(
                'WhatsApp Number',
                value="+919387962120",
                help='Your WhatsApp number with country code',
                key='whatsapp_number_input'
            )
            
            # Twilio credentials are read from environment by default. You can
            # override them here (values will be kept in session state).
            st.text_input("Twilio Account SID", value=st.session_state.twilio_account_sid, key='twilio_account_sid')
            st.text_input("Twilio Auth Token (hidden)", value=st.session_state.twilio_auth_token, type='password', key='twilio_auth_token')
            st.text_input("Twilio WhatsApp Number (from)", value=st.session_state.twilio_phone_number, key='twilio_phone_number', help="E.g. +14155238886")
            if st.session_state.twilio_account_sid and st.session_state.twilio_auth_token and st.session_state.twilio_phone_number:
                st.success("✅ Twilio credentials available (from environment or input)")
            else:
                st.warning("Twilio credentials missing. Set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER in your environment or enter them above.")
        
        st.subheader('🔌 Connection Settings')
        # Get available ports
        ports = [p.device for p in serial.tools.list_ports.comports()]
        if not ports:
            st.error("❌ No COM ports available!")
            port = "No ports available"
        else:
            port = st.selectbox("Select Port", ports, index=ports.index('COM3') if 'COM3' in ports else 0)
        
        baud_rate = st.selectbox(
            "Baud Rate",
            [9600, 115200],
            index=0
        )
        # Enable suggestions toggle
        st.session_state.use_ai = st.checkbox('Enable Smart Suggestions', value=st.session_state.use_ai, key='smart_suggestions_toggle')
        
        if not st.session_state.connected:
            if st.button('🔌 Connect'):
                if port != "No ports available":
                    if connect_to_port(port, baud_rate):
                        st.success('✅ Connected successfully!')
                else:
                    st.error("❌ No port selected!")
        else:
            if st.button('⏏️ Disconnect'):
                if st.session_state.serial_connection:
                    st.session_state.serial_connection.close()
                st.session_state.connected = False
                st.session_state.serial_connection = None
                st.success('✅ Disconnected successfully!')
    
    # Main content area
    if st.session_state.connected:
        # Create columns for data display
        data = read_sensor_data()
        if data:
            # Add to data buffer for plotting
            st.session_state.data_buffer.append(data)
            # Keep last 100 readings
            if len(st.session_state.data_buffer) > 100:
                st.session_state.data_buffer.pop(0)
            
            # Display current values and interactive charts
            display_sensor_values(data)
            if len(st.session_state.data_buffer) > 1:
                create_interactive_charts(st.session_state.data_buffer)
            
            # Send WhatsApp update if enabled
            if st.session_state.enable_whatsapp and st.session_state.whatsapp_number:
                send_whatsapp_update(data)
            
            # Display current values
            display_sensor_values(data)
            
            # Smart suggestion
            suggestion = generate_suggestion(data)
            if suggestion:
                st.markdown('### 💡 Smart Suggestion')
                st.info(suggestion)

            # Display time series plots
            st.markdown("### 📊 Sensor Data History")
            fig = create_time_series_plot(st.session_state.data_buffer)
            if fig:
                st.plotly_chart(fig, width='stretch')
        
        # Small delay to prevent too frequent updates, then request a rerun
        time.sleep(0.1)
        st.rerun()
    else:
        st.info('👆 Please connect to your Arduino using the sidebar controls')

if __name__ == '__main__':
    main()