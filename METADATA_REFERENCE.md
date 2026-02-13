# NEO-6M GPS Receiver - Complete Metadata Reference

## Overview
The NEO-6M receiver outputs NMEA 0183 sentences containing various GPS and navigation data. This document lists all available metadata.

---

## NMEA Sentence Types & Metadata

### 1. **GGA** - Global Positioning System Fix Data
Primary sentence containing position and fix quality information.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `GGA` | GGA |
| `timestamp` | UTC Time | HH:MM:SS.ss | 12:27:43 |
| `latitude` | Latitude | DD.DDDDDD | 37.7749 |
| `lat_dir` | Latitude Direction | N/S | N |
| `longitude` | Longitude | DDD.DDDDDD | -122.4194 |
| `lon_dir` | Longitude Direction | E/W | W |
| `gps_qual` | GPS Quality Indicator | 0-8 | 1 |
| `num_sats` | Number of satellites | 0-24+ | 14 |
| `horizontal_dil` | Horizontal Dilution of Precision | DOP value | 1.2 |
| `altitude` | Altitude above MSL | meters | 83.5 |
| `altitude_units` | Altitude units | M | M |
| `geo_sep` | Geoid separation | meters | 52.3 |
| `geo_sep_units` | Geoid separation units | M | M |
| `age_gps_data` | Age of GPS data | seconds | 0 |
| `ref_station_id` | Reference station ID | 0000-4095 | 0000 |

**Quality Indicator Values:**
- `0` = Invalid / No Fix
- `1` = GPS Fix (SPS)
- `2` = DGPS Fix
- `3` = PPS Fix
- `4` = Real Time Kinematic (RTK)
- `5` = Float RTK
- `6` = Estimated / Dead Reckoning
- `7` = Manual input
- `8` = Simulation mode

---

### 2. **RMC** - Recommended Minimum Navigation Information
Contains basic navigation data and speed.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `RMC` | RMC |
| `timestamp` | UTC Time | HH:MM:SS.ss | 12:27:43 |
| `status` | Status | A/V | A |
| `latitude` | Latitude | DD.DDDDDD | 37.7749 |
| `lat_dir` | Latitude Direction | N/S | N |
| `longitude` | Longitude | DDD.DDDDDD | -122.4194 |
| `lon_dir` | Longitude Direction | E/W | W |
| `spd_over_grnd` | Speed over ground | knots | 0.5 |
| `true_track` | Course over ground (true) | degrees | 245.3 |
| `datestamp` | Date (UTC) | DDMMYY | 120226 |
| `mag_variation` | Magnetic variation | degrees | 1.2 |
| `mag_var_dir` | Magnetic variation direction | E/W | E |
| `mode_indicator` | Mode indicator | A/D/E/N | A |

**Status Values:**
- `A` = Active (valid data)
- `V` = Void (invalid data)

**Mode Indicator Values:**
- `A` = Autonomous
- `D` = DGPS
- `E` = DR (Dead Reckoning)
- `N` = Not valid

---

### 3. **GSA** - DOP and Active Satellites
Contains precision dilution information and satellite IDs.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `GSA` | GSA |
| `select_mode` | Selection mode | A/M | A |
| `fix_type` | Fix type | 1/2/3 | 3 |
| `satellites` | Satellite IDs in use | ID numbers | [1,2,3,4,...] |
| `pdop` | Position DOP | numerical | 1.5 |
| `hdop` | Horizontal DOP | numerical | 0.9 |
| `vdop` | Vertical DOP | numerical | 1.2 |

**Selection Mode:**
- `A` = Automatic
- `M` = Manual

**Fix Type:**
- `1` = No fix
- `2` = 2D fix (lat/lon only)
- `3` = 3D fix (lat/lon/alt)

**DOP (Dilution of Precision) - Lower is Better:**
- `< 1` = Excellent
- `1-2` = Good
- `2-5` = Moderate
- `5-10` = Fair
- `> 10` = Poor

---

### 4. **GSV** - Satellites in View
Detailed information about visible satellites.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `GSV` | GSV |
| `msg_num` | Message number | 1-3 | 1 |
| `msg_total` | Total messages | 1-3 | 3 |
| `sat_num` | Satellite number | 1-32+ | 1 |
| `elevation` | Elevation angle | 0-90 degrees | 45 |
| `azimuth` | Azimuth angle | 0-359 degrees | 123 |
| `signal_strength` | SNR (Signal to Noise Ratio) | 0-99 dB-Hz | 35 |

**SNR (Signal Strength) Guide:**
- `0-20` dB-Hz = Poor
- `20-30` dB-Hz = Fair
- `30-40` dB-Hz = Good
- `40+` dB-Hz = Excellent

---

### 5. **VTG** - Track Made Good and Ground Speed
Contains velocity and heading information.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `VTG` | VTG |
| `true_track` | Track true | degrees | 245.3 |
| `true_track_sym` | Track true symbol | T | T |
| `mag_track` | Track magnetic | degrees | 244.1 |
| `mag_track_sym` | Track magnetic symbol | M | M |
| `spd_over_grnd_kts` | Speed over ground (knots) | float | 5.2 |
| `spd_kts_sym` | Speed knots symbol | N | N |
| `spd_over_grnd_kmh` | Speed over ground (km/h) | float | 9.6 |
| `spd_kmh_sym` | Speed km/h symbol | K | K |
| `mode_indicator` | Mode indicator | A/D/E/N | A |

---

### 6. **GLL** - Geographic Position
Position with status and time.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `GLL` | GLL |
| `latitude` | Latitude | DD.DDDDDD | 37.7749 |
| `lat_dir` | Latitude Direction | N/S | N |
| `longitude` | Longitude | DDD.DDDDDD | -122.4194 |
| `lon_dir` | Longitude Direction | E/W | W |
| `timestamp` | UTC Time | HH:MM:SS.ss | 12:27:43 |
| `status` | Status | A/V | A |
| `mode_indicator` | Mode indicator | A/D/E/N | A |

---

### 7. **RMZ** - Altitude (Proprietary)
Altitude information above mean sea level.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `RMZ` | RMZ |
| `altitude` | Altitude | meters | 510.5 |
| `altitude_unit` | Altitude unit | M/f | M |
| `fix_status` | Fix status | 1/0 | 1 |

---

### 8. **GBS** - RAIM Fault Detection
Estimated position errors.

| Field | Description | Format | Example |
|-------|-------------|--------|---------|
| `sentence_type` | Sentence identifier | `GBS` | GBS |
| `timestamp` | UTC Time | HH:MM:SS.ss | 12:27:43 |
| `lat_err` | Latitude error | meters | 2.5 |
| `lon_err` | Longitude error | meters | 3.1 |
| `alt_err` | Altitude error | meters | 5.2 |
| `failed_sat_id` | Failed satellite ID | number | 0 |
| `integrity_monitor` | Integrity monitor | numerical | 0 |

---

## Complete Data Extract Script

This script extracts ALL metadata from the NEO-6M receiver:

```python
#!/usr/bin/env python3
import serial
import pynmea2
import json

def extract_all_metadata(nmea_line):
    """Extract all available metadata from NMEA sentence"""
    try:
        msg = pynmea2.parse(nmea_line)
        metadata = {}
        
        # Get all attributes from the message
        for attr in dir(msg):
            if not attr.startswith('_'):
                try:
                    value = getattr(msg, attr)
                    if not callable(value):
                        metadata[attr] = value
                except:
                    pass
        
        return metadata
    except:
        return None

# Usage example:
ser = serial.Serial('COM5', 9600, timeout=1)
while True:
    if ser.in_waiting:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line.startswith('$'):
            data = extract_all_metadata(line)
            if data:
                print(json.dumps(data, indent=2, default=str))
```

---

## Metadata by Category

### **Position Data**
- Latitude (degrees)
- Latitude direction (N/S)
- Longitude (degrees)
- Longitude direction (E/W)
- Altitude (meters)
- Geoid separation (meters)

### **Time Data**
- UTC Timestamp (HH:MM:SS.ss)
- UTC Date (DDMMYY)
- Age of GPS data (seconds)

### **Velocity Data**
- Speed over ground (knots)
- Speed over ground (km/h)
- Course over ground - True (degrees)
- Course over ground - Magnetic (degrees)
- Magnetic variation (degrees)
- Magnetic variation direction (E/W)

### **Signal Quality**
- GPS Quality Indicator (0-8)
- Number of satellites
- PDOP (Position Dilution)
- HDOP (Horizontal Dilution)
- VDOP (Vertical Dilution)
- SNR per satellite (dB-Hz)
- Latitude error (meters)
- Longitude error (meters)
- Altitude error (meters)

### **Satellite Data**
- Satellite IDs (in use)
- Satellite elevation (degrees)
- Satellite azimuth (degrees)
- Signal strength per satellite
- Satellites in view

### **Fix Information**
- Fix status (Valid/Invalid)
- Fix type (No fix/2D/3D)
- Selection mode (Auto/Manual)
- Mode indicator (Autonomous/DGPS/DR)

### **Reference Data**
- Reference station ID
- Differential GPS age
- Failed satellite ID (in RAIM)

---

## Unit Conversions

| From | To | Multiply by |
|------|----|----|
| Knots | km/h | 1.852 |
| Knots | m/s | 0.514 |
| Knots | mph | 1.151 |
| Degrees | Radians | π/180 |

---

## Typical Update Rates

| Sentence | Default Rate | Typical Frequency |
|----------|-------------|------------------|
| GGA | 1 Hz | Every 1 second |
| RMC | 1 Hz | Every 1 second |
| GSA | 1 Hz | Every 1 second |
| GSV | 1 Hz | Every 3 seconds (multi-sentence) |
| VTG | 1 Hz | Every 1 second |
| GLL | 1-5 Hz | Configurable |

---

## Accuracy & Error Estimates

### Typical Accuracy (Open Sky)
- **Latitude/Longitude**: ±5-10 meters (SPS mode)
- **Altitude**: ±10-15 meters
- **Velocity**: ±0.1 knots
- **Course**: ±1 degree

### DOP Interpretation
- **HDOP**: Horizontal accuracy multiplier
  - Horizontal Error ≈ HDOP × 5 meters (typical)
- **VDOP**: Vertical accuracy multiplier
  - Vertical Error ≈ VDOP × 10 meters (typical)

---

## Configuration & Performance

The NEO-6M can be configured to:
- **Change update rate**: 1 Hz (default), 2 Hz, 5 Hz, 10 Hz
- **Change NMEA sentence output**: Select which sentences to output
- **Change baud rate**: 4800 (default), 9600, 19200, 38400, 57600, 115200 bps
- **Enable SBAS/WAAS**: For improved accuracy
- **Cold/Warm/Hot start**: Different initialization modes

---

## Notes

1. **Coordinate Format**: Uses decimal degrees (negative = South/West)
2. **Units**: SI units unless otherwise noted
3. **Times**: UTC (Coordinated Universal Time)
4. **Checksum**: Included in some sentences for error detection
5. **Sentence Frequency**: Not all sentences output simultaneously

---

## References

- [u-blox NEO-6 Series Datasheet](https://www.u-blox.com/en/product/neo-6-series)
- [NMEA 0183 Specification](https://en.wikipedia.org/wiki/NMEA_0183)
- [PyNMEA2 Documentation](https://pynmea2.readthedocs.io/)
- [GPS Accuracy Information](https://www.gpsworld.com/)
