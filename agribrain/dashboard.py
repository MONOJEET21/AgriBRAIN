"""Main dashboard application for AgriBrain."""
import streamlit as st
import json
import time
from datetime import datetime
import os
from typing import Dict, Optional

from agribrain.hardware.arduino_interface import ArduinoInterface
from agribrain.core.messaging import WhatsAppMessenger
from agribrain.ui.components import apply_custom_styles, display_sensor_values, create_sensor_charts
from agribrain.modules.utils import generate_rule_based_suggestion, combine_sensor_and_weather_data
from agribrain.modules.weather import get_weather_data

# Load configuration
try:
    with open(os.path.join(os.path.dirname(__file__), 'config/settings.json'), 'r') as f:
        CONFIG = json.load(f)
except Exception as e:
    print(f"Error loading configuration: {e}")
    CONFIG = {
        "arduino": {"default_port": "COM3", "baud_rate": 9600, "timeout": 1},
        "weather": {"api_key": "", "default_city": "Delhi", "update_interval": 600},
        "twilio": {"account_sid": "", "auth_token": "", "phone_number": ""},
        "dashboard": {"update_interval": 0.1, "max_data_points": 100, "port": 8501}
    }

# Page configuration
st.set_page_config(
    page_title="AgriBrain Sensor Dashboard",
    page_icon="🌱",
    layout="wide"
)

# Apply custom styling
apply_custom_styles()

# Initialize session state
if 'data_buffer' not in st.session_state:
    st.session_state.data_buffer = []
if 'arduino' not in st.session_state:
    st.session_state.arduino = ArduinoInterface(
        CONFIG['arduino']['default_port'],
        CONFIG['arduino']['baud_rate'],
        CONFIG['arduino']['timeout']
    )
if 'messenger' not in st.session_state:
    st.session_state.messenger = None
if 'weather_data' not in st.session_state:
    st.session_state.weather_data = None
if 'last_weather_update' not in st.session_state:
    st.session_state.last_weather_update = datetime.fromtimestamp(0)

def initialize_whatsapp(account_sid: str, auth_token: str, phone_number: str) -> None:
    """Initialize WhatsApp messaging with provided credentials."""
    st.session_state.messenger = WhatsAppMessenger(account_sid, auth_token, phone_number)

def update_weather() -> None:
    """Update weather data if enough time has passed."""
    now = datetime.now()
    if (now - st.session_state.last_weather_update).total_seconds() >= CONFIG['weather']['update_interval']:
        st.session_state.weather_data = get_weather_data(CONFIG['weather']['default_city'])
        st.session_state.last_weather_update = now

def main():
    st.title('🌱 AgriBrain Sensor Dashboard')
    
    # Sidebar for connection settings
    with st.sidebar:
        st.header('⚙️ Settings')
        
        # Arduino Connection Settings
        st.subheader('🔌 Arduino Connection')
        ports = ArduinoInterface.list_ports()
        if not ports:
            st.error("❌ No COM ports available!")
            port = "No ports available"
        else:
            port = st.selectbox("Select Port", ports)
        
        if not st.session_state.arduino.connected:
            if st.button('🔌 Connect'):
                if port != "No ports available":
                    st.session_state.arduino.port = port
                    if st.session_state.arduino.connect():
                        st.success('✅ Connected successfully!')
                else:
                    st.error("❌ No port selected!")
        else:
            if st.button('⏏️ Disconnect'):
                st.session_state.arduino.disconnect()
                st.success('✅ Disconnected successfully!')
        
        # WhatsApp Settings
        st.subheader('📱 WhatsApp Notifications')
        enable_whatsapp = st.checkbox('Enable WhatsApp Updates', 
                                    value=bool(st.session_state.messenger))
        
        if enable_whatsapp:
            whatsapp_number = st.text_input('WhatsApp Number', 
                                          value="+919387962120",
                                          help='Your WhatsApp number with country code')
            
            account_sid = st.text_input("Twilio Account SID", 
                                      value=os.getenv('TWILIO_ACCOUNT_SID', ''))
            auth_token = st.text_input("Twilio Auth Token", 
                                     value=os.getenv('TWILIO_AUTH_TOKEN', ''),
                                     type='password')
            phone_number = st.text_input("Twilio WhatsApp Number",
                                       value=os.getenv('TWILIO_PHONE_NUMBER', ''),
                                       help="E.g. +14155238886")
            
            if all([account_sid, auth_token, phone_number]):
                initialize_whatsapp(account_sid, auth_token, phone_number)
                st.success("✅ WhatsApp notifications configured")
            else:
                st.warning("Please provide all Twilio credentials")
    
    # Main content area
    if st.session_state.arduino.connected:
        data = st.session_state.arduino.read_data()
        if data:
            # Update weather data if needed
            update_weather()
            
            # Add to data buffer for plotting
            st.session_state.data_buffer.append(data)
            if len(st.session_state.data_buffer) > CONFIG['dashboard']['max_data_points']:
                st.session_state.data_buffer.pop(0)
            
            # Display current values and charts
            display_sensor_values(data, st.session_state.weather_data)
            if len(st.session_state.data_buffer) > 1:
                create_sensor_charts(st.session_state.data_buffer)
            
            # Send WhatsApp update if enabled
            if st.session_state.messenger:
                message = st.session_state.messenger.format_message(
                    data, st.session_state.weather_data)
                if st.session_state.messenger.should_send_update():
                    st.session_state.messenger.send_message(whatsapp_number, message)
            
            # Show suggestions
            suggestion = generate_rule_based_suggestion(data)
            if suggestion:
                st.markdown('### 💡 Smart Suggestion')
                st.info(suggestion)
        
        # Small delay to prevent too frequent updates
        time.sleep(CONFIG['dashboard']['update_interval'])
        st.rerun()
    else:
        st.info('👆 Please connect to your Arduino using the sidebar controls')

if __name__ == '__main__':
    main()