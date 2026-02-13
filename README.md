# NEO-6M GPS Receiver Web Interface

![alt text](image.png)

A modern web-based interface for the NEO-6M GPS receiver with real-time location tracking on Google Maps.

## Features

✨ **Modern Web Interface**
- Real-time GPS data display
- Interactive Google Maps integration
- Responsive design (works on desktop, tablet, mobile)
- Beautiful user interface with animations

🔌 **Connection Management**
- Auto-detect available serial ports
- One-click connect/disconnect
- Real-time connection status
- Error handling and feedback

📍 **Real-time GPS Tracking**
- Live latitude/longitude updates
- Altitude tracking
- Satellite signal strength monitoring
- Speed calculation
- GPS fix quality status
- UTC timestamp

🗺️ **Google Maps Integration**
- Dynamic marker positioning
- Marker color changes based on satellite count
- Auto-zoom to location when fix acquired
- Multiple map view options

## Prerequisites

- Python 3.7+
- NEO-6M GPS receiver module
- Serial connection (USB to Serial adapter)
- Google Maps API Key (free)

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install pyserial pynmea2 flask
```

### 2. Get Google Maps API Key

1. Go to [Google Cloud Console](https://cloud.google.com/maps-platform)
2. Create a new project
3. Enable "Maps JavaScript API"
4. Create an API key (Credentials > Create Credentials > API Key)
5. (Optional) Restrict key to JavaScript sources for production

### 3. Configure API Key

Edit `templates/index.html` and replace `YOUR_API_KEY_HERE` with your actual API key:

```html
<script src="https://maps.googleapis.com/maps/api/js?key=YOUR_ACTUAL_API_KEY"></script>
```

## Hardware Setup

### NEO-6M Connections

Connect the NEO-6M GPS module to your USB serial adapter:

| NEO-6M Pin | USB Serial |
|-----------|-----------|
| VCC       | 3.3V      |
| GND       | GND       |
| TX        | RX        |
| RX        | TX        |

**Important:** NEO-6M operates at 3.3V. Use a level shifter if your adapter is 5V.

### Antenna

- Connect an external GPS antenna to the antenna connector
- For best results, place antenna outdoors with clear sky view
- Initial fix may take 1-5 minutes (cold start)

## Usage

### Starting the Server

```bash
python main.py
```

Output:
```
============================================================
NEO-6M GPS Receiver Web Server
============================================================

✓ Starting Flask server...

📍 Open your browser and navigate to:
   http://localhost:5000

============================================================
```

### Web Interface

1. **Refresh Ports**: Click 🔄 to scan for available COM ports
2. **Select Port**: Choose the COM port your NEO-6M is connected to
3. **Connect**: Click 🔌 Connect to establish connection
4. **View Data**: GPS data updates in real-time
5. **Check Map**: Your location appears on the Google Map
6. **Disconnect**: Click ❌ Disconnect when done

## API Endpoints

The web server provides these REST API endpoints:

### Get Available Ports
```
GET /api/ports
```
Returns: `{ "ports": ["COM3", "COM5", ...] }`

### Connect to Device
```
POST /api/connect
Content-Type: application/json

{ "port": "COM3" }
```

### Disconnect from Device
```
POST /api/disconnect
```

### Get Current GPS Data
```
GET /api/data
```
Returns:
```json
{
    "latitude": 37.7749,
    "longitude": -122.4194,
    "altitude": 83.5,
    "speed": 0.5,
    "timestamp": "12:27:52+00:00",
    "satellites": 15,
    "fix_quality": 1,
    "status": "connected",
    "error": null
}
```

## Fix Quality Codes

| Code | Status | Meaning |
|------|--------|---------|
| 0 | ❌ Invalid | No fix |
| 1 | ✓ GPS | GPS fix |
| 2 | ✓ DGPS | Differentially corrected GPS |
| 3 | ✓ PPS | Precise Positioning Service |
| 4 | ✓ RTK | Real-time kinematic |
| 5 | ✓ Float RTK | Float RTK |
| 6 | ✓ Estimated | Estimated/Dead reckoning |
| 7 | ✓ Manual | Manual input mode |
| 8 | ✓ Simulation | Simulation mode |

## Troubleshooting

### No ports found
- Check USB connection
- Install CH340 drivers (if using CH340 USB adapter)
- Try different USB ports
- Restart the application

### No GPS fix
- Move antenna outdoors
- Wait 2-5 minutes for cold start
- Check antenna connection
- Ensure clear sky view (not near buildings/trees)

### Map not showing
- Verify Google Maps API key is correct
- Check API key is enabled for Maps JavaScript
- Check browser console for errors (F12)

### GPS position jumps
- Normal during first few minutes
- Accuracy improves with more satellites
- Satellite count shows signal strength

### Server won't start
- Ensure port 5000 is not in use
- Try: `python -m flask run --port 5001`
- Check Python version (requires 3.7+)

## Data Interpretation

### Latitude/Longitude
- Format: Decimal degrees
- Example: 37.7749° N, 122.4194° W

### Altitude
- In meters above sea level
- Subject to atmospheric and multipath errors

### Speed
- In knots (nautical miles per hour)
- Only available when moving

### Satellites
- Number of satellites in view
- 4+ satellites needed for 3D fix
- More satellites = better accuracy

### Fix Quality
- Indicates the reliability of the fix
- Quality 1 = standard GPS fix
- Should be connected to 8+ satellites for best accuracy

## Advanced Configuration

### Change Server Port

In `main.py`, modify the last line:
```python
app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5001)
```

### Change Serial Baud Rate

In `main.py`, modify the `setup_neo6m()` function:
```python
def setup_neo6m(port, baudrate=115200, timeout=1):  # Default 9600
```

### Access from Network

Change `host` in `main.py`:
```python
app.run(host='0.0.0.0', port=5000)  # Accessible from any IP
```

Then access from another computer using server IP:
```
http://192.168.1.100:5000
```

## License

MIT License

## References

- [NEO-6M Datasheet](https://www.u-blox.com/en/product/neo-6-series)
- [NMEA Sentence Format](https://en.wikipedia.org/wiki/NMEA_0183)
- [Google Maps API](https://developers.google.com/maps/documentation/javascript)
- [PyNMEA2 Documentation](https://pynmea2.readthedocs.io/)

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify hardware connections
3. Check browser console for JavaScript errors (F12)
4. Review server logs in terminal
