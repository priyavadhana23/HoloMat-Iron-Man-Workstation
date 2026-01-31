from fastapi import APIRouter
from fastapi.responses import JSONResponse
from hardware.humidity_sensor import humidity_sensor
from datetime import datetime

router = APIRouter()

@router.get("/humidity/current")
async def get_current_humidity():
    """Get current humidity reading from DHT22 sensor"""
    try:
        reading = humidity_sensor.read_sensor()
        
        return JSONResponse({
            "success": True,
            "data": {
                "humidity": reading["humidity"],
                "temperature": reading["temperature"],
                "humidity_unit": "%",
                "temperature_unit": "°C",
                "timestamp": datetime.fromtimestamp(reading["timestamp"]).isoformat(),
                "status": reading["status"],
                "sensor_type": "DHT22",
                "gpio_pin": humidity_sensor.gpio_pin
            },
            "message": f"Humidity: {reading['humidity']}%, Temperature: {reading['temperature']}°C"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e),
            "message": "Failed to read humidity sensor"
        }, status_code=500)

@router.get("/humidity/only")
async def get_humidity_value():
    """Get only humidity percentage"""
    try:
        humidity = humidity_sensor.get_humidity_only()
        
        return JSONResponse({
            "success": True,
            "humidity": humidity,
            "unit": "%",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)

@router.get("/humidity/test")
async def test_humidity_sensor():
    """Test if humidity sensor is working"""
    try:
        is_working = humidity_sensor.test_sensor()
        reading = humidity_sensor.read_sensor()
        
        return JSONResponse({
            "success": True,
            "sensor_working": is_working,
            "test_reading": {
                "humidity": reading["humidity"],
                "temperature": reading["temperature"],
                "status": reading["status"]
            },
            "hardware_available": humidity_sensor.sensor_type is not None,
            "gpio_pin": humidity_sensor.gpio_pin,
            "message": "Sensor test completed"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e),
            "message": "Sensor test failed"
        }, status_code=500)

@router.get("/humidity/status")
async def get_sensor_status():
    """Get humidity sensor status and info"""
    return JSONResponse({
        "success": True,
        "sensor": {
            "type": "DHT22",
            "model": "Temperature & Humidity Sensor",
            "gpio_pin": humidity_sensor.gpio_pin,
            "hardware_available": humidity_sensor.sensor_type is not None,
            "last_reading": humidity_sensor.last_reading,
            "specifications": {
                "humidity_range": "0-100%",
                "humidity_accuracy": "±2%",
                "temperature_range": "-40 to 80°C",
                "temperature_accuracy": "±0.5°C",
                "sampling_rate": "0.5 Hz (once every 2 seconds)"
            }
        },
        "status": "operational" if humidity_sensor.sensor_type else "simulated"
    })
