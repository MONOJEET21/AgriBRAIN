#include <ArduinoJson.h>
#include <DHT.h>

// Pin Definitions
#define DHTPIN 2          // DHT11 sensor pin
#define SOIL_MOISTURE A0  // Soil moisture sensor pin
#define MQ135_PIN A1      // MQ135 air quality sensor pin
#define DHTTYPE DHT11     // DHT11 sensor type

// Calibration values for soil moisture sensor
#define SOIL_MOISTURE_AIR 920    // Value in air (dry)
#define SOIL_MOISTURE_WATER 350  // Value in water (wet)

// Initialize sensors
DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  // Create JSON document
  StaticJsonDocument<200> doc;
  
  // Read sensors
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();
  int soilMoisture = analogRead(SOIL_MOISTURE);
  int airQuality = analogRead(MQ135_PIN);
  
  // Map soil moisture to percentage (0-100%)
  // Constrain the sensor value between our calibration points
  soilMoisture = constrain(soilMoisture, SOIL_MOISTURE_WATER, SOIL_MOISTURE_AIR);
  // Map the constrained value to 0-100%
  int soilMoisturePercent = map(soilMoisture, SOIL_MOISTURE_AIR, SOIL_MOISTURE_WATER, 0, 100);
  
  // Check if any reads failed
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("{\"error\":\"Failed to read from DHT sensor\"}");
    return;
  }
  
  // Populate JSON document
  doc["temperature"] = temperature;
  doc["humidity"] = humidity;
  doc["soil_moisture"] = soilMoisturePercent;
  doc["air_quality"] = airQuality;
  
  // Send JSON over serial
  serializeJson(doc, Serial);
  Serial.println();
  
  // Wait 2 seconds between measurements
  delay(2000);
}