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
import requests
from openai import OpenAI
import matplotlib.pyplot as plt
import numpy as np

# Configure page
st.set_page_config(
    page_title="AgriBrain Smart Dashboard",
    layout="wide",
    page_icon="🌱"
)

# Initialize session state
if 'data_buffer' not in st.session_state:
    st.session_state.data_buffer = []
    st.session_state.weather_data = None
    st.session_state.last_weather_update = 0
    st.session_state.ai_suggestion = None

# Constants
import os
# Default location and buffer settings
LOCATION = "Bengaluru"  # Default location
MAX_BUFFER_SIZE = 100

# Initialize session state for API key if not exists
if 'weather_api_key' not in st.session_state:
    st.session_state.weather_api_key = os.getenv('OPENWEATHER_API_KEY', '')
    st.session_state.weather_api_valid = False

# Weather API settings
USE_WEATHER_API = True  # We'll handle API key validation in the UI

def get_weather_data(location, api_key):
    """Fetch weather data for the given location"""
    if not api_key:
        return None
        
    current_time = time.time()
    if (st.session_state.weather_data is None or 
        current_time - st.session_state.last_weather_update > 300):  # Update every 5 minutes
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raise an exception for bad status codes
            
            data = response.json()
            
            # Validate response structure
            if 'cod' in data and str(data['cod']) != '200':
                if str(data['cod']) == '401':
                    st.session_state.weather_api_valid = False
                    st.error("Invalid API key. Please check your OpenWeather API key.")
                else:
                    st.error(f"API Error: {data.get('message', 'Unknown error')}")
                return None
            
            if 'main' not in data or 'weather' not in data:
                st.warning("Unexpected weather data format received")
                return None
                
            st.session_state.weather_data = data
            st.session_state.last_weather_update = current_time
            st.session_state.weather_api_valid = True
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                st.session_state.weather_api_valid = False
                st.error("Invalid API key. Please check your OpenWeather API key.")
            else:
                st.error(f"HTTP Error: {str(e)}")
            return None
        except requests.exceptions.RequestException as e:
            st.error(f"Network Error: {str(e)}")
            return None
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")
            return None
    
    return st.session_state.weather_data

def get_ai_suggestion(sensor_data):
    """Get AI suggestions based on sensor data"""
    client = OpenAI()  # Make sure to set OPENAI_API_KEY in environment variables
    
    # Prepare the prompt with sensor data
    prompt = f"""
    Based on these agricultural sensor readings:
    - Temperature: {sensor_data.get('temp', 'N/A')}°C
    - Humidity: {sensor_data.get('humidity', 'N/A')}%
    - Soil Moisture: {sensor_data.get('moisture', 'N/A')}%
    - Air Quality: {sensor_data.get('air_quality', 'N/A')}

    Provide a short, practical suggestion for optimal plant growth and health. 
    Focus on immediate actions needed based on these readings.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an agricultural expert assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Error getting AI suggestion: {e}")
        return None

# Sidebar for Arduino connection
with st.sidebar:
    st.header("🔌 Device Connection")
    
    # Get available ports
    import serial.tools.list_ports
    available_ports = [port.device for port in serial.tools.list_ports.comports()]
    if not available_ports:
        available_ports = ["No ports available"]
    
    port = st.selectbox("Select Arduino Port", available_ports, 
                       index=available_ports.index("COM3") if "COM3" in available_ports else 0,
                       key="arduino_port")
    
    baud_rate = st.selectbox("Baud Rate", [9600, 115200, 57600, 38400, 19200], 
                            index=0,
                            key="baud_rate")
    
    if 'serial_connected' not in st.session_state:
        st.session_state.serial_connected = False
    
    if not st.session_state.serial_connected:
        connect = st.button("Connect to Arduino", key="connect_button")
    else:
        if st.button("Disconnect", key="disconnect_button"):
            st.session_state.serial_connected = False
            if 'serial_connection' in st.session_state:
                try:
                    st.session_state.serial_connection.close()
                    del st.session_state.serial_connection
                except:
                    pass
    
    if st.session_state.serial_connected:
        st.success("✅ Connected to Arduino")

# Main content
st.title("🌱 AgriBrain Smart Agriculture Dashboard")

# Weather section
st.sidebar.header("⛅ Weather Settings")
api_key = st.sidebar.text_input(
    "OpenWeather API Key", 
    value=st.session_state.weather_api_key,
    type="password",
    key="weather_api_key_input"
)

if api_key:
    st.session_state.weather_api_key = api_key

location = st.sidebar.text_input("Location", LOCATION, key="weather_location")
update_weather = st.sidebar.button("Update Weather", key="update_weather_button")

# Show API key status
if st.session_state.weather_api_valid:
    st.sidebar.success("✅ API Key Valid")
elif api_key:
    st.sidebar.warning("⚠️ API Key Not Validated")
else:
    st.sidebar.info("ℹ️ Enter OpenWeather API Key")
    st.sidebar.markdown("""
    To get an API key:
    1. Sign up at [OpenWeatherMap](https://openweathermap.org)
    2. Go to API keys section
    3. Copy your API key
    4. Paste it above
    """)

    if update_weather or st.session_state.weather_data is None:
        try:
            weather_data = get_weather_data(location)
            if weather_data and 'main' in weather_data and 'weather' in weather_data:
                col1, col2, col3 = st.columns(3)
                with col1:
                    if 'temp' in weather_data['main']:
                        st.metric("Outside Temperature", f"{weather_data['main']['temp']:.1f}°C")
                    else:
                        st.metric("Outside Temperature", "N/A")
                with col2:
                    if 'humidity' in weather_data['main']:
                        st.metric("Humidity", f"{weather_data['main']['humidity']}%")
                    else:
                        st.metric("Humidity", "N/A")
                with col3:
                    if weather_data['weather'] and len(weather_data['weather']) > 0:
                        st.metric("Weather", weather_data['weather'][0].get('description', 'N/A').capitalize())
                    else:
                        st.metric("Weather", "N/A")
            else:
                st.warning("Unable to fetch weather data. Please check your location and try again.")
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                st.error("Invalid OpenWeather API key. Please check your API key and try again.")
                USE_WEATHER_API = False  # Disable weather functionality
            else:
                st.error(f"HTTP Error: {str(e)}")
        except requests.exceptions.RequestException as e:
            st.error(f"Network Error: {str(e)}")
        except Exception as e:
            st.error(f"Error: {str(e)}")

# Function to check if port is available
def is_port_available(port_name):
    try:
        s = serial.Serial(port_name)
        s.close()
        return True
    except:
        return False

# Function to close all instances of a port
def close_port(port_name):
    import psutil
    for proc in psutil.process_iter():
        try:
            for conns in proc.connections(kind='all'):
                if port_name in str(conns):
                    proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
            pass

# Arduino data reading and processing
if connect and not st.session_state.serial_connected:
    try:
        # First try to close any existing connections
        if 'serial_connection' in st.session_state:
            try:
                st.session_state.serial_connection.close()
                del st.session_state.serial_connection
            except:
                pass
        
        # Check if port is in use
        if not is_port_available(port):
            st.warning(f"Port {port} is in use. Attempting to close existing connections...")
            close_port(port)
            time.sleep(1)  # Wait for port to be released
        
        # Try to open the port with admin privileges if needed
        try:
            st.session_state.serial_connection = serial.Serial(port, baud_rate, timeout=1)
        except PermissionError:
            st.error(f"Permission denied for {port}. Try running the application as administrator.")
            st.session_state.serial_connected = False
            raise
        
        st.session_state.serial_connected = True
        st.success(f"Successfully connected to {port}")
        st.rerun()  # Updated from experimental_rerun to rerun
        
    except Exception as e:
        st.error(f"Failed to connect to {port}: {str(e)}")
        st.error("Troubleshooting steps:")
        st.error("1. Make sure Arduino is properly connected")
        st.error("2. Try unplugging and reconnecting the Arduino")
        st.error("3. Close any other programs that might be using the port")
        st.error("4. Run the application as administrator")
        st.error("5. Try selecting a different COM port")
        st.session_state.serial_connected = False

# Read data if connected
if st.session_state.serial_connected and 'serial_connection' in st.session_state:
    try:
        if st.session_state.serial_connection.in_waiting:
            data = st.session_state.serial_connection.readline().decode('utf-8').strip()
            
            if data:
                if data.startswith("{"):
                    try:
                        sensor_data = json.loads(data)
                        if "temp_c" in sensor_data:
                            processed_data = {
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                                "temp": sensor_data["temp_c"],
                                "humidity": sensor_data["hum_pct"],
                                "moisture": sensor_data["soil_pct"],
                                "air_quality": sensor_data["mq_raw"]
                            }
                            
                            # Add to buffer
                            st.session_state.data_buffer.append(processed_data)
                            if len(st.session_state.data_buffer) > MAX_BUFFER_SIZE:
                                st.session_state.data_buffer.pop(0)
                            
                            # Get AI suggestion
                            suggestion = get_ai_suggestion(processed_data)
                            if suggestion:
                                st.session_state.ai_suggestion = suggestion
                    except json.JSONDecodeError as e:
                        st.warning(f"Error parsing Arduino data: {e}")
    except Exception as e:
        st.error(f"Error reading Arduino data: {e}")
        st.session_state.serial_connected = False
        if 'serial_connection' in st.session_state:
            try:
                st.session_state.serial_connection.close()
            except:
                pass

# Data visualization
if st.session_state.data_buffer:
    # Convert buffer to DataFrame
    df = pd.DataFrame(st.session_state.data_buffer)
    
    # Create tabs for different visualizations
    tab1, tab2, tab3 = st.tabs(["📊 Real-time Charts", "📈 Historical Trends", "🤖 AI Insights"])
    
    with tab1:
        # Real-time sensor metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Temperature", f"{df['temp'].iloc[-1]:.1f}°C",
                     f"{df['temp'].iloc[-1] - df['temp'].iloc[-2]:.1f}°C" if len(df) > 1 else None)
        with col2:
            st.metric("Humidity", f"{df['humidity'].iloc[-1]:.1f}%",
                     f"{df['humidity'].iloc[-1] - df['humidity'].iloc[-2]:.1f}%" if len(df) > 1 else None)
        with col3:
            st.metric("Soil Moisture", f"{df['moisture'].iloc[-1]:.1f}%",
                     f"{df['moisture'].iloc[-1] - df['moisture'].iloc[-2]:.1f}%" if len(df) > 1 else None)
        with col4:
            st.metric("Air Quality", f"{df['air_quality'].iloc[-1]:.0f}",
                     f"{df['air_quality'].iloc[-1] - df['air_quality'].iloc[-2]:.0f}" if len(df) > 1 else None)
        
        # Plotly real-time charts
        fig = make_subplots(rows=2, cols=2)
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['temp'], name="Temperature"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['humidity'], name="Humidity"), row=1, col=2)
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['moisture'], name="Soil Moisture"), row=2, col=1)
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['air_quality'], name="Air Quality"), row=2, col=2)
        fig.update_layout(height=600, title_text="Sensor Readings Over Time")
        st.plotly_chart(fig, width='stretch')
    
    with tab2:
        # Matplotlib historical analysis
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Temperature and Humidity correlation
        ax1.scatter(df['temp'], df['humidity'], alpha=0.5)
        ax1.set_xlabel('Temperature (°C)')
        ax1.set_ylabel('Humidity (%)')
        ax1.set_title('Temperature vs Humidity Correlation')
        
        # Soil Moisture trend
        ax2.plot(df.index, df['moisture'], label='Soil Moisture')
        ax2.set_xlabel('Time')
        ax2.set_ylabel('Moisture (%)')
        ax2.set_title('Soil Moisture Trend')
        ax2.legend()
        
        plt.tight_layout()
        st.pyplot(fig)
        
        # Additional historical stats
        st.subheader("Statistical Analysis")
        col1, col2 = st.columns(2)
        with col1:
            st.write("Temperature Statistics:")
            st.write(df['temp'].describe())
        with col2:
            st.write("Moisture Statistics:")
            st.write(df['moisture'].describe())
    
    with tab3:
        # AI Insights
        if st.session_state.ai_suggestion:
            st.info("🤖 AI Recommendation:", icon="🌿")
            st.write(st.session_state.ai_suggestion)
        
        # Historical recommendations
        st.subheader("Trend Analysis")
        temp_trend = "stable" if len(df) < 2 else "rising" if df['temp'].iloc[-1] > df['temp'].iloc[-2] else "falling"
        moisture_trend = "stable" if len(df) < 2 else "rising" if df['moisture'].iloc[-1] > df['moisture'].iloc[-2] else "falling"
        
        st.write(f"Temperature is {temp_trend}")
        st.write(f"Soil moisture is {moisture_trend}")

# Auto-refresh
time.sleep(1)
st.rerun()