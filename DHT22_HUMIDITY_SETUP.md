# 🌡️ Real DHT22 Humidity Sensor Setup Guide

## 📦 Hardware Required
- **DHT22 Sensor** (AM2302) - Temperature & Humidity sensor
- **Raspberry Pi** (3B+, 4, or Zero W)
- **3x Jumper Wires** (Female-to-Female)
- **10kΩ Resistor** (pull-up resistor, optional - some DHT22 modules have it built-in)

## 🔌 Wiring Diagram

```
DHT22 Sensor → Raspberry Pi
━━━━━━━━━━━━━━━━━━━━━━━━━
Pin 1 (VCC)  → Pin 1 (3.3V)
Pin 2 (DATA) → Pin 7 (GPIO 4)
Pin 3 (NC)   → Not Connected
Pin 4 (GND)  → Pin 6 (GND)
```

**Visual Wiring:**
```
DHT22 Sensor (Front View)
┌─────────────┐
│  1  2  3  4 │
│  │  │  │  │ │
└──┼──┼──┼──┼─┘
   │  │  │  │
   │  │  │  └─── GND (Pin 6)
   │  │  └────── Not Connected
   │  └───────── GPIO 4 (Pin 7) + 10kΩ to VCC
   └──────────── 3.3V (Pin 1)
```

## 🛠️ Software Installation

### 1. Install DHT22 Library on Raspberry Pi
```bash
# Update system
sudo apt-get update
sudo apt-get upgrade

# Install dependencies
sudo apt-get install python3-pip python3-dev

# Install Adafruit DHT library
pip install Adafruit-DHT
```

### 2. Test Sensor Connection
```bash
cd /Users/priyavadhanam/Holomat/holomat-backend
source venv/bin/activate
python hardware/humidity_sensor.py
```

**Expected Output:**
```
✅ DHT22 library available
✅ DHT22 Sensor initialized on GPIO 4

🧪 Testing DHT22 Humidity Sensor...
==================================================

Reading 1/5:
  Temperature: 23.4°C
  Humidity: 47.2%
  Status: success
📊 DHT22 Reading: 23.4°C, 47.2%

Reading 2/5:
  Temperature: 23.5°C
  Humidity: 47.1%
  Status: success
...
```

## 🌐 API Endpoints

### Get Current Humidity & Temperature
```bash
GET http://localhost:8001/api/humidity/current
```

**Response:**
```json
{
  "success": true,
  "data": {
    "humidity": 47.2,
    "temperature": 23.4,
    "humidity_unit": "%",
    "temperature_unit": "°C",
    "timestamp": "2025-01-21T14:30:45",
    "status": "success",
    "sensor_type": "DHT22",
    "gpio_pin": 4
  },
  "message": "Humidity: 47.2%, Temperature: 23.4°C"
}
```

### Get Only Humidity Value
```bash
GET http://localhost:8001/api/humidity/only
```

**Response:**
```json
{
  "success": true,
  "humidity": 47.2,
  "unit": "%",
  "timestamp": "2025-01-21T14:30:45"
}
```

### Test Sensor
```bash
GET http://localhost:8001/api/humidity/test
```

**Response:**
```json
{
  "success": true,
  "sensor_working": true,
  "test_reading": {
    "humidity": 47.2,
    "temperature": 23.4,
    "status": "success"
  },
  "hardware_available": true,
  "gpio_pin": 4,
  "message": "Sensor test completed"
}
```

### Get Sensor Status
```bash
GET http://localhost:8001/api/humidity/status
```

**Response:**
```json
{
  "success": true,
  "sensor": {
    "type": "DHT22",
    "model": "Temperature & Humidity Sensor",
    "gpio_pin": 4,
    "hardware_available": true,
    "specifications": {
      "humidity_range": "0-100%",
      "humidity_accuracy": "±2%",
      "temperature_range": "-40 to 80°C",
      "temperature_accuracy": "±0.5°C",
      "sampling_rate": "0.5 Hz (once every 2 seconds)"
    }
  },
  "status": "operational"
}
```

## 🖥️ Display in HoloMat UI

### Update Measure Mode to Show Real Humidity

The humidity data will automatically appear in:
- **Measure Mode** - Real-time humidity percentage
- **Home Mode** - Environmental sensor status
- **Analytics Mode** - Humidity trend charts

## 🧪 Testing Without Hardware

If you don't have the DHT22 sensor connected, the system will automatically use **simulation mode** with realistic values:

```json
{
  "humidity": 45.3,
  "temperature": 22.1,
  "status": "simulated"
}
```

## 🔧 Troubleshooting

### Sensor Not Detected
```bash
# Check GPIO permissions
sudo usermod -a -G gpio $USER

# Reboot Raspberry Pi
sudo reboot
```

### Reading Errors
- **Check wiring** - Ensure connections are secure
- **Add pull-up resistor** - 10kΩ between DATA and VCC
- **Wait 2 seconds** - DHT22 needs time between readings
- **Check power** - Use 3.3V, not 5V

### Permission Denied
```bash
# Run with sudo (not recommended for production)
sudo python hardware/humidity_sensor.py

# Or fix permissions
sudo chmod 666 /dev/gpiomem
```

## 📊 Sensor Specifications

| Parameter | Value |
|-----------|-------|
| **Humidity Range** | 0-100% RH |
| **Humidity Accuracy** | ±2% RH |
| **Temperature Range** | -40 to 80°C |
| **Temperature Accuracy** | ±0.5°C |
| **Sampling Rate** | 0.5 Hz (2 seconds) |
| **Operating Voltage** | 3.3-5V DC |
| **Current** | 1-1.5 mA |

## 🚀 Start Backend with Real Sensor

```bash
cd holomat-backend
source venv/bin/activate
uvicorn main:app --reload --port 8001
```

Now your HoloMat will use **real humidity sensor data** from the DHT22! 🌡️✨

## 📱 View in Dashboard

Access: http://localhost:5173
- Go to **Measure Mode** 
- See real-time humidity percentage
- Watch live updates every 2 seconds

Your circular dome now displays **real environmental data**! 🎯
