"""
Real DHT22 Humidity Sensor Integration
Connect DHT22 sensor to Raspberry Pi GPIO 4
"""

import time
from typing import Dict, Optional

# Try to import real sensor library
try:
    import Adafruit_DHT
    SENSOR_AVAILABLE = True
    print("✅ DHT22 library available")
except ImportError:
    SENSOR_AVAILABLE = False
    print("⚠️ DHT22 library not found. Install: pip install Adafruit-DHT")

class RealHumiditySensor:
    def __init__(self, gpio_pin: int = 4):
        """
        Initialize DHT22 humidity sensor
        
        Args:
            gpio_pin: GPIO pin number (default: 4)
        """
        self.gpio_pin = gpio_pin
        self.sensor_type = Adafruit_DHT.DHT22 if SENSOR_AVAILABLE else None
        self.last_reading = {"temperature": 0.0, "humidity": 0.0, "timestamp": 0}
        
        if SENSOR_AVAILABLE:
            print(f"✅ DHT22 Sensor initialized on GPIO {gpio_pin}")
        else:
            print("❌ DHT22 Sensor not available - using simulation")
    
    def read_sensor(self) -> Dict[str, float]:
        """
        Read temperature and humidity from DHT22 sensor
        
        Returns:
            Dict with temperature (°C), humidity (%), and timestamp
        """
        if not SENSOR_AVAILABLE:
            # Fallback simulation
            import random
            return {
                "temperature": round(22.0 + random.uniform(-2, 2), 1),
                "humidity": round(45.0 + random.uniform(-5, 5), 1),
                "timestamp": time.time(),
                "status": "simulated"
            }
        
        try:
            # Read from real DHT22 sensor
            humidity, temperature = Adafruit_DHT.read_retry(
                self.sensor_type, 
                self.gpio_pin,
                retries=3,
                delay_seconds=2
            )
            
            if humidity is not None and temperature is not None:
                # Validate readings (DHT22 range: -40 to 80°C, 0-100% humidity)
                if -40 <= temperature <= 80 and 0 <= humidity <= 100:
                    reading = {
                        "temperature": round(temperature, 1),
                        "humidity": round(humidity, 1),
                        "timestamp": time.time(),
                        "status": "success"
                    }
                    self.last_reading = reading
                    print(f"📊 DHT22 Reading: {temperature:.1f}°C, {humidity:.1f}%")
                    return reading
                else:
                    print(f"⚠️ Invalid reading: Temp={temperature}, Humidity={humidity}")
                    return self._get_last_or_default()
            else:
                print("❌ Failed to read from DHT22 sensor")
                return self._get_last_or_default()
                
        except Exception as e:
            print(f"❌ DHT22 sensor error: {e}")
            return self._get_last_or_default()
    
    def _get_last_or_default(self) -> Dict[str, float]:
        """Return last valid reading or default values"""
        if self.last_reading["timestamp"] > 0:
            return {**self.last_reading, "status": "cached"}
        return {
            "temperature": 22.0,
            "humidity": 45.0,
            "timestamp": time.time(),
            "status": "default"
        }
    
    def get_humidity_only(self) -> float:
        """Get only humidity value"""
        reading = self.read_sensor()
        return reading["humidity"]
    
    def get_temperature_only(self) -> float:
        """Get only temperature value"""
        reading = self.read_sensor()
        return reading["temperature"]
    
    def test_sensor(self) -> bool:
        """Test if sensor is working"""
        if not SENSOR_AVAILABLE:
            print("⚠️ DHT22 library not installed")
            return False
        
        try:
            reading = self.read_sensor()
            if reading["status"] == "success":
                print(f"✅ Sensor test passed: {reading['temperature']}°C, {reading['humidity']}%")
                return True
            else:
                print(f"❌ Sensor test failed: {reading['status']}")
                return False
        except Exception as e:
            print(f"❌ Sensor test error: {e}")
            return False

# Global instance
humidity_sensor = RealHumiditySensor(gpio_pin=4)

# Quick test function
def test_humidity_sensor():
    """Test the humidity sensor"""
    print("\n🧪 Testing DHT22 Humidity Sensor...")
    print("=" * 50)
    
    for i in range(5):
        print(f"\nReading {i+1}/5:")
        data = humidity_sensor.read_sensor()
        print(f"  Temperature: {data['temperature']}°C")
        print(f"  Humidity: {data['humidity']}%")
        print(f"  Status: {data['status']}")
        time.sleep(2)
    
    print("\n" + "=" * 50)
    print("✅ Test complete!")

if __name__ == "__main__":
    test_humidity_sensor()
