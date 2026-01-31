/*
 * Arduino DHT22 Humidity Sensor for HoloMat
 * Sends humidity and temperature data via Serial (USB)
 * 
 * Hardware:
 * - DHT22 sensor connected to Digital Pin 2
 * - VCC to 5V, GND to GND
 * 
 * Install Library:
 * Arduino IDE -> Tools -> Manage Libraries -> Search "DHT sensor library" by Adafruit
 */

#include <DHT.h>

// DHT22 Configuration
#define DHTPIN 2        // Digital pin connected to DHT22
#define DHTTYPE DHT22   // DHT 22 (AM2302)

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  // Start serial communication at 9600 baud
  Serial.begin(9600);
  
  // Initialize DHT sensor
  dht.begin();
  
  // Wait for serial connection
  delay(2000);
  Serial.println("DHT22 Sensor Ready");
}

void loop() {
  // Wait 2 seconds between readings (DHT22 requirement)
  delay(2000);
  
  // Read humidity and temperature
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();
  
  // Check if readings are valid
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("ERROR:Failed to read from DHT sensor");
    return;
  }
  
  // Send data in JSON format for easy parsing
  Serial.print("{\"humidity\":");
  Serial.print(humidity, 1);
  Serial.print(",\"temperature\":");
  Serial.print(temperature, 1);
  Serial.print(",\"status\":\"success\"}");
  Serial.println();
  
  // Also send human-readable format
  Serial.print("Humidity: ");
  Serial.print(humidity, 1);
  Serial.print("%  Temperature: ");
  Serial.print(temperature, 1);
  Serial.println("°C");
}
