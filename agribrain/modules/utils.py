"""Utility functions for the AgriBrain dashboard."""
from datetime import datetime
from typing import Dict, Optional, Union

def generate_rule_based_suggestion(data: Dict[str, Union[float, str]]) -> str:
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
    return ' '.join(suggestions[:3])

def combine_sensor_and_weather_data(sensor_data: Dict[str, Union[float, str]], 
                                  weather_data: Optional[Dict[str, Union[float, str]]]) -> Dict[str, Union[float, str]]:
    """Combine Arduino sensor data with weather API data."""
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