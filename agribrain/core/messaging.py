"""Messaging functionality for WhatsApp notifications."""
from datetime import datetime
from typing import Dict, Optional, Union
from twilio.rest import Client

class WhatsAppMessenger:
    def __init__(self, account_sid: str, auth_token: str, phone_number: str):
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.phone_number = phone_number
        self.client = Client(account_sid, auth_token) if account_sid and auth_token else None
        self.last_sent = datetime.fromtimestamp(0)

    def format_message(self, data: Dict[str, Union[float, str]], weather_data: Optional[Dict[str, Union[float, str]]] = None) -> str:
        """Format sensor data for WhatsApp message."""
        temp = data.get('temperature', data.get('temp_c', 0))
        humidity = data.get('humidity', data.get('hum_pct', 0))
        soil = data.get('soil_moisture', data.get('soil_pct', 0))
        air = data.get('air_quality', data.get('mq_raw', 0))
        
        message = "🌱 AgriBrain Sensor Update:\n\n"
        message += f"🌡️ Temperature: {temp:.1f}°C → {'Normal ✅' if 20 <= temp <= 30 else 'Warning ⚠️'}\n"
        message += f"💧 Humidity: {humidity:.1f}% → {'Normal ✅' if 30 <= humidity <= 70 else 'Warning ⚠️'}\n"
        message += f"🌿 Soil Moisture: {soil:.1f}% → {'Optimal ✅' if 30 <= soil <= 70 else 'Warning ⚠️'}\n"
        
        # Air quality status
        air_status = "Excellent 🌿" if air < 50 else "Good ✅" if air < 100 else "Moderate ⚠️" if air < 200 else "Poor ❌"
        message += f"🌬️ Air Quality: {air:.0f} → {air_status}\n"
        
        if weather_data:
            message += f"\n🌤️ Weather: {weather_data.get('description', '').capitalize()}"
            if 'temp' in weather_data:
                message += f" | {weather_data['temp']:.1f}°C"
            if 'humidity' in weather_data:
                message += f" | {weather_data['humidity']}% humidity"
        
        return message

    def send_message(self, to_number: str, message: str) -> bool:
        """Send WhatsApp message using Twilio client."""
        if not self.client:
            print("WhatsApp messaging not configured")
            return False

        try:
            msg = self.client.messages.create(
                from_=f'whatsapp:{self.phone_number}',
                to=f'whatsapp:{to_number}',
                body=message
            )
            return bool(getattr(msg, 'sid', None))
        except Exception as e:
            print(f"Error sending WhatsApp message: {e}")
            return False

    def should_send_update(self, min_interval: int = 300) -> bool:
        """Check if enough time has passed since last message."""
        now = datetime.now()
        if (now - self.last_sent).total_seconds() >= min_interval:
            self.last_sent = now
            return True
        return False