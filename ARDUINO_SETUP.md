# 🔌 Arduino DHT22 Humidity Sensor Setup

## ✅ Complete Setup Guide

### 📦 **What You Need:**
1. Arduino Uno/Nano (any Arduino)
2. DHT22 sensor
3. 3 jumper wires
4. USB cable (Arduino to Mac)

---

## 🔧 **Step 1: Wire DHT22 to Arduino**

```
DHT22 Pin → Arduino Pin
━━━━━━━━━━━━━━━━━━━━━━
Pin 1 (VCC)  → 5V
Pin 2 (DATA) → Digital Pin 2
Pin 3 (NC)   → Not connected
Pin 4 (GND)  → GND
```

---

## 💻 **Step 2: Upload Arduino Code**

### Install DHT Library:
1. Open Arduino IDE
2. Go to: **Tools → Manage Libraries**
3. Search: **"DHT sensor library"**
4. Install: **"DHT sensor library by Adafruit"**
5. Also install: **"Adafruit Unified Sensor"**

### Upload Code:
1. Open: `/Users/priyavadhanam/Holomat/arduino/DHT22_HoloMat.ino`
2. Select Board: **Tools → Board → Arduino Uno**
3. Select Port: **Tools → Port → /dev/cu.usbmodem...**
4. Click: **Upload** (→ button)

### Verify Output:
1. Open: **Tools → Serial Monitor**
2. Set baud rate: **9600**
3. You should see:
```
DHT22 Sensor Ready
{"humidity":47.2,"temperature":23.4,"status":"success"}
Humidity: 47.2%  Temperature: 23.4°C
```

---

## 🐍 **Step 3: Test Python Connection**

```bash
cd /Users/priyavadhanam/Holomat/holomat-backend
source venv/bin/activate
python hardware/arduino_sensor.py
```

**Expected Output:**
```
✅ Found Arduino on: /dev/cu.usbmodem14201
✅ Connected to Arduino on /dev/cu.usbmodem14201

🧪 Testing Arduino DHT22 Sensor...
==================================================
Reading sensor data (Press Ctrl+C to stop)...

📊 Arduino: 47.2% RH, 23.4°C
Humidity: 47.2%
Temperature: 23.4°C
Status: success
```

---

## 🚀 **Step 4: Start Backend with Arduino**

```bash
cd holomat-backend
source venv/bin/activate
uvicorn main:app --reload --port 8001
```

---

## 🌐 **Step 5: Test API**

### Get Humidity Data:
```bash
curl http://localhost:8001/api/arduino/humidity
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
    "status": "success",
    "source": "Arduino DHT22",
    "port": "/dev/cu.usbmodem14201"
  },
  "message": "Humidity: 47.2%, Temperature: 23.4°C"
}
```

### Check Arduino Status:
```bash
curl http://localhost:8001/api/arduino/status
```

### Reconnect Arduino:
```bash
curl http://localhost:8001/api/arduino/reconnect
```

---

## 🖥️ **Step 6: View in HoloMat Dashboard**

### Start Frontend:
```bash
cd "frontend UI"
npm run dev
```

### Access:
```
http://localhost:5173
```

### Update Measure Mode to show Arduino data:
The humidity will display in:
- **Measure Mode** → Environmental sensors
- **Home Mode** → System status
- **Analytics** → Humidity charts

---

## 🔍 **Troubleshooting**

### Arduino Not Found?
```bash
# List all USB devices
ls /dev/cu.*

# Common Arduino ports on Mac:
# /dev/cu.usbmodem14201
# /dev/cu.usbserial-1420
```

### Permission Denied?
```bash
# Give permission to serial port
sudo chmod 666 /dev/cu.usbmodem*
```

### No Data Received?
1. Check wiring (especially DATA pin to Pin 2)
2. Verify Arduino code uploaded successfully
3. Check Serial Monitor shows data
4. Close Serial Monitor before running Python script
5. Restart Arduino (unplug/replug USB)

### Wrong Port?
Edit `arduino_sensor.py` and manually set port:
```python
arduino_sensor = ArduinoHumiditySensor(port='/dev/cu.usbmodem14201')
```

---

## 📊 **API Endpoints**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/arduino/humidity` | GET | Get current humidity & temp |
| `/api/arduino/status` | GET | Check Arduino connection |
| `/api/arduino/reconnect` | GET | Reconnect to Arduino |

---

## ✅ **Quick Start Checklist**

- [ ] Wire DHT22 to Arduino (Pin 2)
- [ ] Install DHT library in Arduino IDE
- [ ] Upload `DHT22_HoloMat.ino` to Arduino
- [ ] Verify Serial Monitor shows data
- [ ] Install pyserial: `pip install pyserial`
- [ ] Test: `python hardware/arduino_sensor.py`
- [ ] Start backend: `uvicorn main:app --reload --port 8001`
- [ ] Test API: `curl http://localhost:8001/api/arduino/humidity`
- [ ] View in HoloMat dashboard

---

## 🎯 **You're Done!**

Your HoloMat now displays **REAL humidity data** from Arduino DHT22 sensor! 🌡️✨

The circular dome will show live humidity readings every 2 seconds.
