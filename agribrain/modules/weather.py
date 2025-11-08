"""Weather-related functionality for the AgriBrain dashboard."""
import requests
from typing import Dict, Optional, Union

def get_weather_data(location: str = "Delhi") -> Optional[Dict[str, Union[float, str]]]:
    """Fetch weather data from OpenWeather API."""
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
        print(f"Error fetching weather data: {str(e)}")
        return None

def fetch_weather(city: str, api_key: str) -> Optional[Dict[str, Union[float, str]]]:
    """Fetch current weather for a city using OpenWeatherMap API."""
    if not city or not api_key:
        return None
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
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