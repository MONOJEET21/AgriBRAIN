# AgriBrain Smart Agriculture Dashboard

A real-time monitoring system for smart agriculture using Arduino sensors and a Streamlit dashboard.

## Project Structure

```
agribrain/
├── config/
│   └── settings.json         # Configuration settings
├── core/
│   └── messaging.py         # WhatsApp messaging functionality
├── hardware/
│   └── arduino_interface.py # Arduino communication
├── ui/
│   └── components.py        # UI components and styling
├── modules/
│   ├── utils.py            # Utility functions
│   └── weather.py          # Weather API integration
├── dashboard.py            # Main Streamlit application
└── requirements.txt        # Python dependencies
```

## Features

- Real-time sensor monitoring
- Interactive data visualization
- WhatsApp notifications
- Weather integration
- Smart suggestions
- Dark-themed modern UI

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure settings in `config/settings.json`:
   - Arduino settings (port, baud rate)
   - Weather API key
   - Twilio credentials for WhatsApp
   - Dashboard preferences

3. Run the dashboard:
   ```bash
   streamlit run dashboard.py
   ```

## Environment Variables

The following environment variables can be set:
- `TWILIO_ACCOUNT_SID`: Your Twilio account SID
- `TWILIO_AUTH_TOKEN`: Your Twilio auth token
- `TWILIO_PHONE_NUMBER`: Your Twilio WhatsApp number

## Arduino Setup

1. Connect your Arduino board
2. Upload the corresponding Arduino code
3. Select the correct COM port in the dashboard
4. Click Connect

## Features

1. **Sensor Monitoring**
   - Temperature
   - Humidity
   - Soil Moisture
   - Air Quality

2. **Weather Integration**
   - Local weather data
   - Temperature comparison
   - Weather forecasts

3. **Notifications**
   - WhatsApp alerts
   - Status updates
   - Smart suggestions

4. **Data Visualization**
   - Real-time graphs
   - Historical data
   - Trend analysis

## License

MIT License