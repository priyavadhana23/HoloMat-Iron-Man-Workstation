from fastapi import APIRouter
from fastapi.responses import JSONResponse
from hardware.arduino_sensor import arduino_sensor
from datetime import datetime

router = APIRouter()

@router.get("/arduino/humidity")
async def get_arduino_humidity():
    """Get current humidity from Arduino DHT22 sensor"""
    try:
        data = arduino_sensor.read_sensor()
        
        return JSONResponse({
            "success": True,
            "data": {
                "humidity": data.get("humidity", 0.0),
                "temperature": data.get("temperature", 0.0),
                "humidity_unit": "%",
                "temperature_unit": "°C",
                "timestamp": datetime.now().isoformat(),
                "status": data.get("status", "unknown"),
                "source": "Arduino DHT22",
                "port": arduino_sensor.port
            },
            "message": f"Humidity: {data.get('humidity', 0)}%, Temperature: {data.get('temperature', 0)}°C"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e),
            "message": "Failed to read Arduino sensor"
        }, status_code=500)

@router.get("/arduino/status")
async def get_arduino_status():
    """Get Arduino connection status"""
    is_connected = arduino_sensor.is_connected()
    
    return JSONResponse({
        "success": True,
        "arduino": {
            "connected": is_connected,
            "port": arduino_sensor.port,
            "baudrate": arduino_sensor.baudrate,
            "sensor_type": "DHT22",
            "last_reading": arduino_sensor.last_reading
        },
        "status": "connected" if is_connected else "disconnected"
    })

@router.get("/arduino/reconnect")
async def reconnect_arduino():
    """Reconnect to Arduino"""
    try:
        arduino_sensor.disconnect()
        arduino_sensor.port = arduino_sensor.find_arduino_port()
        
        if arduino_sensor.port:
            success = arduino_sensor.connect()
            return JSONResponse({
                "success": success,
                "port": arduino_sensor.port,
                "message": "Reconnected to Arduino" if success else "Failed to reconnect"
            })
        else:
            return JSONResponse({
                "success": False,
                "message": "Arduino not found"
            })
            
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)
