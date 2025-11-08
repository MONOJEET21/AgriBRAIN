# AgriBrain - Smart Agriculture Monitoring System

A comprehensive IoT-based agriculture monitoring system that combines Arduino sensors with a real-time dashboard for smart farming.

## Features

🌡️ **Real-time Monitoring**
- Temperature and humidity tracking
- Soil moisture measurement
- Air quality monitoring
- Weather integration

📱 **Smart Notifications**
- WhatsApp alerts for critical conditions
- Customizable thresholds
- Instant status updates

📊 **Interactive Dashboard**
- Real-time data visualization
- Historical data trends
- Smart suggestions
- Weather comparisons

🤖 **Smart Analysis**
- AI-powered suggestions
- Trend analysis
- Predictive alerts

## Project Structure

```
agribrain/
├── arduino_code/             # Arduino sensor implementation
│   └── agribrain_sensor.ino
├── agribrain/               # Python package
│   ├── config/             # Configuration files
│   ├── core/              # Core functionality
│   ├── hardware/          # Hardware interface
│   ├── ui/               # UI components
│   └── modules/          # Utility modules
├── docs/                  # Documentation
├── .env.example          # Environment variables template
├── requirements.txt      # Python dependencies
└── README.md            # Project documentation
```

## Prerequisites

- Python 3.8+
- Arduino IDE
- Arduino Uno/Nano
- Required Sensors:
  - DHT11 (Temperature/Humidity)
  - Soil Moisture Sensor
  - MQ135 Air Quality Sensor

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/agribrain.git
   cd agribrain
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

4. **Upload Arduino code**
   - Open `arduino_code/agribrain_sensor.ino` in Arduino IDE
   - Install required libraries:
     - ArduinoJson
     - DHT sensor library
   - Upload to your Arduino board

## Usage

1. **Start the dashboard**
   ```bash
   streamlit run agribrain/dashboard.py
   ```

2. **Connect Arduino**
   - Select the correct COM port in the dashboard
   - Click "Connect"

3. **Configure notifications**
   - Add your WhatsApp number
   - Set up Twilio credentials
   - Enable notifications

## Hardware Setup

### Components
- Arduino Uno/Nano
- DHT11 Sensor
- Soil Moisture Sensor
- MQ135 Air Quality Sensor
- Connecting wires

### Wiring
1. **DHT11**
   - VCC → 5V
   - GND → GND
   - DATA → D2

2. **Soil Moisture Sensor**
   - VCC → 5V
   - GND → GND
   - AO → A0

3. **MQ135**
   - VCC → 5V
   - GND → GND
   - AO → A1

## Configuration

The system can be configured through:
1. `.env` file for sensitive credentials
2. `config/settings.json` for general settings
3. Dashboard UI for runtime settings

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Thanks to all contributors
- Streamlit for the amazing dashboard framework
- Arduino community for sensor libraries

## Support

For support, email your.email@example.com or open an issue in the repository.# AgriBRAIN
# AgriBRAIN
# AgriBRAIN
