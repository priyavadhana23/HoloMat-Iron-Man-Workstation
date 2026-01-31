"""
Arduino Serial Reader for DHT22 Humidity Sensor
Reads data from Arduino via USB serial port
"""

import serial
import serial.tools.list_ports
import json
import time
from typing import Optional, Dict

class ArduinoHumiditySensor:
    def __init__(self, port: Optional[str] = None, baudrate: int = 9600):
        """
        Initialize Arduino serial connection
        
        Args:
            port: Serial port (e.g., '/dev/cu.usbmodem14201' on Mac)
            baudrate: Serial baud rate (default: 9600)
        """
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None
        self.last_reading = {"humidity": 0.0, "temperature": 0.0, "status": "disconnected"}
        
        if port is None:
            self.port = self.find_arduino_port()
        
        if self.port:
            self.connect()
    
    def find_arduino_port(self) -> Optional[str]:
        """Auto-detect Arduino USB port on Mac"""
        ports = serial.tools.list_ports.comports()
        
        for port in ports:
            # Look for Arduino USB ports
            if 'usbmodem' in port.device or 'usbserial' in port.device:
                print(f"✅ Found Arduino on: {port.device}")
                return port.device
        
        print("❌ No Arduino found. Available ports:")
        for port in ports:
            print(f"  - {port.device}: {port.description}")
        
        return None
    
    def connect(self) -> bool:
        """Connect to Arduino via serial"""
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=2
            )
            time.sleep(2)  # Wait for Arduino to reset
            print(f"✅ Connected to Arduino on {self.port}")
            return True
        except Exception as e:
            print(f"❌ Failed to connect: {e}")
            return False
    
    def read_sensor(self) -> Dict[str, float]:
        """Read humidity and temperature from Arduino"""
        if not self.serial_connection or not self.serial_connection.is_open:
            return {
                "humidity": 0.0,
                "temperature": 0.0,
                "status": "disconnected",
                "error": "Arduino not connected"
            }
        
        try:
            # Read line from Arduino
            if self.serial_connection.in_waiting > 0:
                line = self.serial_connection.readline().decode('utf-8').strip()
                
                # Try to parse JSON data
                if line.startswith('{'):
                    try:
                        data = json.loads(line)
                        self.last_reading = data
                        print(f"📊 Arduino: {data['humidity']}% RH, {data['temperature']}°C")
                        return data
                    except json.JSONDecodeError:
                        pass
            
            # Return last valid reading if no new data
            return self.last_reading
            
        except Exception as e:
            print(f"❌ Read error: {e}")
            return {
                "humidity": 0.0,
                "temperature": 0.0,
                "status": "error",
                "error": str(e)
            }
    
    def get_humidity_only(self) -> float:
        """Get only humidity value"""
        data = self.read_sensor()
        return data.get("humidity", 0.0)
    
    def get_temperature_only(self) -> float:
        """Get only temperature value"""
        data = self.read_sensor()
        return data.get("temperature", 0.0)
    
    def is_connected(self) -> bool:
        """Check if Arduino is connected"""
        return self.serial_connection is not None and self.serial_connection.is_open
    
    def disconnect(self):
        """Close serial connection"""
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print("🔌 Disconnected from Arduino")
    
    def list_available_ports(self):
        """List all available serial ports"""
        ports = serial.tools.list_ports.comports()
        print("\n📡 Available Serial Ports:")
        for port in ports:
            print(f"  {port.device}")
            print(f"    Description: {port.description}")
            print(f"    Hardware ID: {port.hwid}")
        print()

# Global instance
arduino_sensor = ArduinoHumiditySensor()

# Test function
def test_arduino_sensor():
    """Test Arduino humidity sensor"""
    print("\n🧪 Testing Arduino DHT22 Sensor...")
    print("=" * 50)
    
    if not arduino_sensor.is_connected():
        print("❌ Arduino not connected!")
        arduino_sensor.list_available_ports()
        return
    
    print("Reading sensor data (Press Ctrl+C to stop)...\n")
    
    try:
        while True:
            data = arduino_sensor.read_sensor()
            print(f"Humidity: {data.get('humidity', 0)}%")
            print(f"Temperature: {data.get('temperature', 0)}°C")
            print(f"Status: {data.get('status', 'unknown')}")
            print("-" * 30)
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n✅ Test stopped")
    finally:
        arduino_sensor.disconnect()

if __name__ == "__main__":
    test_arduino_sensor()
