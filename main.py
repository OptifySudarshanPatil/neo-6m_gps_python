#!/usr/bin/env python3
"""
NEO-6M GPS Receiver Web Server
Reads GPS data from NEO-6M receiver via serial port and displays on web interface
"""

import serial
import time
import sys
import threading
import json
from flask import Flask, render_template, jsonify, request
from datetime import datetime

# Try to import required modules
try:
    import pynmea2
except ImportError:
    print("Installing pynmea2...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pynmea2"])
    import pynmea2

try:
    from flask import Flask
except ImportError:
    print("Installing flask...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
    from flask import Flask

# Global variables
app = Flask(__name__)
gps_serial = None
gps_data = {
    # Position Data
    'latitude': None,
    'longitude': None,
    'altitude': None,
    'geoid_separation': None,
    'lat_dir': None,
    'lon_dir': None,
    
    # Time Data
    'timestamp': None,
    'date': None,
    'age_gps_data': None,
    
    # Velocity Data
    'speed': None,  # knots
    'speed_kmh': None,  # km/h
    'course_true': None,
    'course_magnetic': None,
    'magnetic_variation': None,
    
    # Signal Quality
    'fix_quality': None,
    'satellites': None,
    'hdop': None,
    'vdop': None,
    'pdop': None,
    'lat_error': None,
    'lon_error': None,
    'alt_error': None,
    
    # Satellite Data
    'satellite_ids': None,
    'satellites_in_view': None,
    'satellite_details': [],  # [{id, elevation, azimuth, snr}, ...]
    
    # Fix Information
    'fix_type': None,  # 1=no fix, 2=2D, 3=3D
    'selection_mode': None,
    'mode_indicator': None,
    'status_msg': 'No Fix',
    
    # Reference Data
    'ref_station_id': None,
    
    # Connection Status
    'status': 'disconnected',
    'error': None,
    'last_update': None
}
reading_thread = None
keep_reading = False


def find_available_ports():
    """Find all available serial ports"""
    ports = []
    
    # Windows COM ports
    if sys.platform.startswith('win'):
        for i in range(1, 256):
            port = f'COM{i}'
            try:
                s = serial.Serial(port, timeout=0.1)
                ports.append(port)
                s.close()
            except (serial.SerialException, OSError):
                pass
    else:
        # Linux/Mac ports
        import glob
        ports = glob.glob('/dev/tty*') + glob.glob('/dev/cu*')
    
    return sorted(ports)


def setup_neo6m(port, baudrate=9600, timeout=1):
    """Setup NEO-6M GPS receiver connection"""
    try:
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=timeout,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS
        )
        return ser
    except (serial.SerialException, OSError) as e:
        return None


def extract_safe(obj, attr, convert_type=None):
    """Safely extract attribute from object"""
    try:
        value = getattr(obj, attr, None)
        if value is None or value == '':
            return None
        if convert_type:
            return convert_type(value)
        return value
    except:
        return None


def read_gps_continuous(ser):
    """Continuously read GPS data from serial port"""
    global gps_data, keep_reading
    
    while keep_reading:
        try:
            if ser.in_waiting:
                try:
                    line = ser.readline().decode('utf-8', errors='ignore').strip()
                    
                    if line.startswith('$'):
                        try:
                            msg = pynmea2.parse(line)
                            gps_data['last_update'] = datetime.now().isoformat()
                            
                            # GGA sentence - Position and fix data
                            if msg.sentence_type == 'GGA':
                                gps_data['timestamp'] = str(extract_safe(msg, 'timestamp'))
                                gps_data['latitude'] = extract_safe(msg, 'latitude', float)
                                gps_data['longitude'] = extract_safe(msg, 'longitude', float)
                                gps_data['lat_dir'] = extract_safe(msg, 'lat_dir')
                                gps_data['lon_dir'] = extract_safe(msg, 'lon_dir')
                                gps_data['altitude'] = extract_safe(msg, 'altitude', float)
                                gps_data['geoid_separation'] = extract_safe(msg, 'geo_sep', float)
                                gps_data['fix_quality'] = extract_safe(msg, 'gps_qual', int)
                                gps_data['satellites'] = extract_safe(msg, 'num_sats', int)
                                gps_data['hdop'] = extract_safe(msg, 'horizontal_dil', float)
                                gps_data['age_gps_data'] = extract_safe(msg, 'age_gps_data', float)
                                gps_data['ref_station_id'] = extract_safe(msg, 'ref_station_id')
                                
                                # Determine fix status
                                if gps_data['fix_quality'] == 0:
                                    gps_data['status_msg'] = 'No Fix'
                                elif gps_data['fix_quality'] == 1:
                                    gps_data['status_msg'] = 'GPS Fix'
                                elif gps_data['fix_quality'] == 2:
                                    gps_data['status_msg'] = 'DGPS Fix'
                                elif gps_data['fix_quality'] == 4:
                                    gps_data['status_msg'] = 'RTK Fix'
                                else:
                                    gps_data['status_msg'] = f'Fix Type {gps_data["fix_quality"]}'
                                
                                if gps_data['latitude'] and gps_data['longitude']:
                                    gps_data['status'] = 'connected'
                                    gps_data['error'] = None
                            
                            # RMC sentence - Recommended Minimum
                            elif msg.sentence_type == 'RMC':
                                gps_data['timestamp'] = str(extract_safe(msg, 'timestamp'))
                                gps_data['date'] = str(extract_safe(msg, 'datestamp'))
                                gps_data['latitude'] = extract_safe(msg, 'latitude', float) or gps_data['latitude']
                                gps_data['longitude'] = extract_safe(msg, 'longitude', float) or gps_data['longitude']
                                gps_data['lat_dir'] = extract_safe(msg, 'lat_dir')
                                gps_data['lon_dir'] = extract_safe(msg, 'lon_dir')
                                gps_data['speed'] = extract_safe(msg, 'spd_over_grnd', float)
                                gps_data['course_true'] = extract_safe(msg, 'true_track', float)
                                gps_data['magnetic_variation'] = extract_safe(msg, 'mag_variation', float)
                                gps_data['mode_indicator'] = extract_safe(msg, 'mode_indicator')
                                
                                # Convert speed to km/h
                                if gps_data['speed']:
                                    gps_data['speed_kmh'] = round(gps_data['speed'] * 1.852, 2)
                            
                            # GSA sentence - DOP and active satellites
                            elif msg.sentence_type == 'GSA':
                                gps_data['selection_mode'] = extract_safe(msg, 'select_mode')
                                gps_data['fix_type'] = extract_safe(msg, 'fix_type', int)
                                gps_data['pdop'] = extract_safe(msg, 'pdop', float)
                                gps_data['hdop'] = extract_safe(msg, 'hdop', float) or gps_data['hdop']
                                gps_data['vdop'] = extract_safe(msg, 'vdop', float)
                                
                                # Extract satellite IDs
                                sat_ids = []
                                for i in range(1, 13):
                                    sat_id = extract_safe(msg, f'sv_id{i}')
                                    if sat_id:
                                        sat_ids.append(int(sat_id))
                                if sat_ids:
                                    gps_data['satellite_ids'] = sat_ids
                            
                            # GSV sentence - Satellites in view
                            elif msg.sentence_type == 'GSV':
                                gps_data['satellites_in_view'] = extract_safe(msg, 'num_sv_in_view', int)
                                
                                # Extract satellite details
                                sat_data = {
                                    'id': extract_safe(msg, 'sv_id', int),
                                    'elevation': extract_safe(msg, 'elevation', float),
                                    'azimuth': extract_safe(msg, 'azimuth', float),
                                    'snr': extract_safe(msg, 'signal_strength', float)
                                }
                                if sat_data['id']:
                                    # Remove duplicate if exists
                                    gps_data['satellite_details'] = [s for s in gps_data['satellite_details'] if s['id'] != sat_data['id']]
                                    gps_data['satellite_details'].append(sat_data)
                            
                            # VTG sentence - Track and speed
                            elif msg.sentence_type == 'VTG':
                                gps_data['course_true'] = extract_safe(msg, 'true_track', float) or gps_data['course_true']
                                gps_data['course_magnetic'] = extract_safe(msg, 'mag_track', float)
                                gps_data['speed'] = extract_safe(msg, 'spd_over_grnd_kts', float) or gps_data['speed']
                                gps_data['speed_kmh'] = extract_safe(msg, 'spd_over_grnd_kmh', float) or gps_data['speed_kmh']
                            
                            # GLL sentence - Position
                            elif msg.sentence_type == 'GLL':
                                gps_data['latitude'] = extract_safe(msg, 'latitude', float) or gps_data['latitude']
                                gps_data['longitude'] = extract_safe(msg, 'longitude', float) or gps_data['longitude']
                                gps_data['timestamp'] = str(extract_safe(msg, 'timestamp')) or gps_data['timestamp']
                            
                            # GBS sentence - Error estimates
                            elif msg.sentence_type == 'GBS':
                                gps_data['timestamp'] = str(extract_safe(msg, 'timestamp'))
                                gps_data['lat_error'] = extract_safe(msg, 'lat_err', float)
                                gps_data['lon_error'] = extract_safe(msg, 'lon_err', float)
                                gps_data['alt_error'] = extract_safe(msg, 'alt_err', float)
                        
                        except (pynmea2.ParseError, ValueError, AttributeError):
                            pass
                
                except (UnicodeDecodeError, AttributeError):
                    pass
            
            time.sleep(0.1)
        
        except Exception as e:
            gps_data['status'] = 'error'
            gps_data['error'] = str(e)
            break


# Flask Routes

@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/api/ports', methods=['GET'])
def get_ports():
    """Get available serial ports"""
    ports = find_available_ports()
    return jsonify({'ports': ports})


@app.route('/api/connect', methods=['POST'])
def connect():
    """Connect to GPS device"""
    global gps_serial, reading_thread, keep_reading
    
    data = request.get_json()
    port = data.get('port')
    
    if not port:
        return jsonify({'success': False, 'error': 'Port not specified'}), 400
    
    # Close existing connection
    if gps_serial:
        keep_reading = False
        if reading_thread:
            reading_thread.join(timeout=2)
        gps_serial.close()
        gps_serial = None
    
    # Try to connect
    gps_serial = setup_neo6m(port)
    
    if not gps_serial:
        gps_data['status'] = 'error'
        gps_data['error'] = f'Failed to connect to {port}'
        return jsonify({'success': False, 'error': f'Failed to connect to {port}'}), 400
    
    # Start reading thread
    keep_reading = True
    reading_thread = threading.Thread(target=read_gps_continuous, args=(gps_serial,), daemon=True)
    reading_thread.start()
    
    gps_data['status'] = 'connected'
    gps_data['error'] = None
    
    return jsonify({'success': True, 'message': f'Connected to {port}'})


@app.route('/api/disconnect', methods=['POST'])
def disconnect():
    """Disconnect from GPS device"""
    global gps_serial, reading_thread, keep_reading
    
    keep_reading = False
    
    if reading_thread:
        reading_thread.join(timeout=2)
    
    if gps_serial:
        gps_serial.close()
        gps_serial = None
    
    gps_data['status'] = 'disconnected'
    gps_data['error'] = None
    
    return jsonify({'success': True, 'message': 'Disconnected'})


@app.route('/api/data', methods=['GET'])
def get_data():
    """Get current GPS data"""
    return jsonify(gps_data)


@app.route('/api/metadata', methods=['GET'])
def get_detailed_metadata():
    """Get detailed metadata organized by category"""
    metadata = {
        'position': {
            'latitude': gps_data['latitude'],
            'longitude': gps_data['longitude'],
            'latitude_direction': gps_data['lat_dir'],
            'longitude_direction': gps_data['lon_dir'],
            'altitude_meters': gps_data['altitude'],
            'geoid_separation_meters': gps_data['geoid_separation']
        },
        'time': {
            'timestamp_utc': gps_data['timestamp'],
            'date_utc': gps_data['date'],
            'age_gps_data_seconds': gps_data['age_gps_data'],
            'last_update': gps_data['last_update']
        },
        'velocity': {
            'speed_knots': gps_data['speed'],
            'speed_kmh': gps_data['speed_kmh'],
            'course_true_degrees': gps_data['course_true'],
            'course_magnetic_degrees': gps_data['course_magnetic'],
            'magnetic_variation_degrees': gps_data['magnetic_variation']
        },
        'signal_quality': {
            'fix_quality_code': gps_data['fix_quality'],
            'fix_quality_text': get_fix_quality_text(gps_data['fix_quality']),
            'number_of_satellites': gps_data['satellites'],
            'satellites_in_view': gps_data['satellites_in_view'],
            'hdop': gps_data['hdop'],
            'vdop': gps_data['vdop'],
            'pdop': gps_data['pdop'],
            'latitude_error_meters': gps_data['lat_error'],
            'longitude_error_meters': gps_data['lon_error'],
            'altitude_error_meters': gps_data['alt_error']
        },
        'satellites': {
            'satellite_ids_in_use': gps_data['satellite_ids'],
            'satellite_details': gps_data['satellite_details']
        },
        'fix_information': {
            'fix_type': gps_data['fix_type'],
            'fix_type_text': get_fix_type_text(gps_data['fix_type']),
            'selection_mode': gps_data['selection_mode'],
            'selection_mode_text': 'Automatic' if gps_data['selection_mode'] == 'A' else 'Manual',
            'mode_indicator': gps_data['mode_indicator'],
            'status_message': gps_data['status_msg']
        },
        'reference': {
            'reference_station_id': gps_data['ref_station_id']
        },
        'connection': {
            'status': gps_data['status'],
            'error': gps_data['error']
        }
    }
    return jsonify(metadata)


@app.route('/api/metadata/export', methods=['GET'])
def export_metadata_csv():
    """Export current GPS metadata as CSV"""
    csv_lines = []
    csv_lines.append('# NEO-6M GPS Receiver - Metadata Export')
    csv_lines.append(f'# Exported: {datetime.now().isoformat()}')
    csv_lines.append('')
    
    # Position Data
    csv_lines.append('## Position Data')
    csv_lines.append(f'Latitude,{gps_data["latitude"]}')
    csv_lines.append(f'Longitude,{gps_data["longitude"]}')
    csv_lines.append(f'Altitude (m),{gps_data["altitude"]}')
    csv_lines.append(f'Geoid Separation (m),{gps_data["geoid_separation"]}')
    csv_lines.append('')
    
    # Time Data
    csv_lines.append('## Time Data')
    csv_lines.append(f'Timestamp UTC,{gps_data["timestamp"]}')
    csv_lines.append(f'Date UTC,{gps_data["date"]}')
    csv_lines.append('')
    
    # Velocity Data
    csv_lines.append('## Velocity Data')
    csv_lines.append(f'Speed (knots),{gps_data["speed"]}')
    csv_lines.append(f'Speed (km/h),{gps_data["speed_kmh"]}')
    csv_lines.append(f'Course True (degrees),{gps_data["course_true"]}')
    csv_lines.append(f'Course Magnetic (degrees),{gps_data["course_magnetic"]}')
    csv_lines.append('')
    
    # Signal Quality
    csv_lines.append('## Signal Quality')
    csv_lines.append(f'Fix Quality,{get_fix_quality_text(gps_data["fix_quality"])}')
    csv_lines.append(f'Satellites,{gps_data["satellites"]}')
    csv_lines.append(f'Satellites in View,{gps_data["satellites_in_view"]}')
    csv_lines.append(f'HDOP,{gps_data["hdop"]}')
    csv_lines.append(f'VDOP,{gps_data["vdop"]}')
    csv_lines.append(f'PDOP,{gps_data["pdop"]}')
    csv_lines.append('')
    
    # Fix Information
    csv_lines.append('## Fix Information')
    csv_lines.append(f'Fix Type,{get_fix_type_text(gps_data["fix_type"])}')
    csv_lines.append(f'Status,{gps_data["status_msg"]}')
    
    csv_content = '\n'.join(csv_lines)
    return csv_content, 200, {'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename="gps_metadata.csv"'}


def get_fix_quality_text(quality):
    """Get fix quality description"""
    quality_map = {
        0: '❌ Invalid',
        1: '✓ GPS',
        2: '✓ DGPS',
        3: '✓ PPS',
        4: '✓ RTK',
        5: '✓ Float RTK',
        6: '✓ Estimated',
        7: '✓ Manual',
        8: '✓ Simulation'
    }
    return quality_map.get(quality, '?')


def get_fix_type_text(fix_type):
    """Get fix type description"""
    fix_map = {
        1: 'No Fix',
        2: '2D Fix (lat/lon)',
        3: '3D Fix (lat/lon/alt)'
    }
    return fix_map.get(fix_type, '?')


if __name__ == '__main__':
    try:
        print("=" * 60)
        print("NEO-6M GPS Receiver Web Server")
        print("=" * 60)
        print("\n✓ Starting Flask server...")
        print("\n📍 Open your browser and navigate to:")
        print("   http://localhost:5000")
        print("\n" + "=" * 60)
        app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        keep_reading = False
        if gps_serial:
            gps_serial.close()
        print("✓ Cleanup complete")
