"""UI components for the AgriBrain dashboard."""
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
from typing import Dict, List, Union

def apply_custom_styles():
    """Apply custom CSS styling to the dashboard."""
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
        .status-normal { color: #4ade80; font-weight: bold; }
        .status-warning { color: #fbbf24; font-weight: bold; }
        .status-danger { color: #f87171; font-weight: bold; }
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
    </style>
    """, unsafe_allow_html=True)

def display_sensor_values(data: Dict[str, Union[float, str]], weather_data: Dict[str, Union[float, str]] = None):
    """Display current sensor values with icons and status."""
    st.markdown('<h1 class="dashboard-title">🌱 AgriBrain Smart Agriculture Dashboard</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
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
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown('<h2 class="section-header">🌱 Soil & Air</h2>', unsafe_allow_html=True)
        
        soil = data.get('soil_moisture', data.get('soil_pct', 0))
        air = data.get('air_quality', data.get('mq_raw', 0))
        
        soil_class = "status-normal" if 30 <= soil <= 70 else "status-warning"
        air_class = "status-normal" if air < 100 else "status-warning" if air < 200 else "status-danger"
        
        st.markdown(f"""
            <div class="metric-value">
                Soil Moisture: {soil:.1f}%
                <span class="{soil_class}">
                    {" ✓ Optimal" if 30 <= soil <= 70 else " ⚠️ Warning"}
                </span>
            </div>
            <div class="metric-value">
                Air Quality: {air:.0f}
                <span class="{air_class}">
                    {" 🌿 Excellent" if air < 50 else " ✅ Good" if air < 100 else " ⚠️ Moderate" if air < 200 else " ❌ Poor"}
                </span>
            </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if weather_data:
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown('<h2 class="section-header">☁️ Weather Conditions</h2>', unsafe_allow_html=True)
            st.markdown(f"""
                <div class="metric-value">Temperature: {weather_data['temp']:.1f}°C</div>
                <div class="metric-value">Humidity: {weather_data['humidity']}%</div>
                <div class="metric-value">Conditions: {weather_data['description'].title()}</div>
                <div class="metric-value">Wind: {weather_data.get('wind_speed', 0)} m/s</div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

def create_sensor_charts(data_buffer: List[Dict[str, Union[float, str]]]):
    """Create interactive charts for sensor data visualization."""
    if not data_buffer:
        return
        
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<h2 class="section-header">📊 Sensor Data Trends</h2>', unsafe_allow_html=True)
    
    times = [datetime.fromisoformat(d['timestamp']) for d in data_buffer]
    temps = [d.get('temperature', d.get('temp_c', 0)) for d in data_buffer]
    hums = [d.get('humidity', d.get('hum_pct', 0)) for d in data_buffer]
    soils = [d.get('soil_moisture', d.get('soil_pct', 0)) for d in data_buffer]
    airs = [d.get('air_quality', d.get('mq_raw', 0)) for d in data_buffer]

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Temperature (°C)', 'Humidity (%)', 
                       'Soil Moisture (%)', 'Air Quality'),
        vertical_spacing=0.15,
        horizontal_spacing=0.1
    )

    # Add traces with custom styling
    fig.add_trace(
        go.Scatter(x=times, y=temps, name='Temperature',
                  line=dict(color='#f97316', width=2.5),
                  mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=hums, name='Humidity',
                  line=dict(color='#38bdf8', width=2.5),
                  mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=1, col=2
    )
    fig.add_trace(
        go.Scatter(x=times, y=soils, name='Soil Moisture',
                  line=dict(color='#4ade80', width=2.5),
                  mode='lines+markers',
                  marker=dict(size=6, symbol='circle')),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=airs, name='Air Quality',
                  line=dict(color='#a78bfa', width=2.5),
                  mode='lines+markers',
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