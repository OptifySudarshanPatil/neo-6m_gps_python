#!/usr/bin/env python3
"""
NEO-6M GPS Receiver - Metadata Extractor
Displays all available metadata from the GPS receiver
"""

import serial
import time
import json
import sys
import argparse
from datetime import datetime

try:
    import pynmea2
except ImportError:
    print("Installing pynmea2...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pynmea2"])
    import pynmea2


class GPSMetadataExtractor:
    """Extract and display all GPS metadata"""
    
    # Define all possible metadata fields by NMEA sentence type
    METADATA_MAP = {
        'GGA': {
            'sentence_type': 'Global Positioning System Fix Data',
            'fields': {
                'timestamp': 'UTC Time (HH:MM:SS.ss)',
                'latitude': 'Latitude (degrees)',
                'lat_dir': 'Latitude Direction (N/S)',
                'longitude': 'Longitude (degrees)',
                'lon_dir': 'Longitude Direction (E/W)',
                'gps_qual': 'GPS Quality Indicator (0-8)',
                'num_sats': 'Number of Satellites',
                'horizontal_dil': 'Horizontal Dilution of Precision (HDOP)',
                'altitude': 'Altitude above MSL (meters)',
                'geo_sep': 'Geoid Separation (meters)',
                'age_gps_data': 'Age of GPS Data (seconds)',
                'ref_station_id': 'Reference Station ID'
            }
        },
        'RMC': {
            'sentence_type': 'Recommended Minimum Navigation Information',
            'fields': {
                'timestamp': 'UTC Time (HH:MM:SS.ss)',
                'status': 'Status (A=valid, V=invalid)',
                'latitude': 'Latitude (degrees)',
                'lat_dir': 'Latitude Direction (N/S)',
                'longitude': 'Longitude (degrees)',
                'lon_dir': 'Longitude Direction (E/W)',
                'spd_over_grnd': 'Speed over Ground (knots)',
                'true_track': 'Course over Ground (degrees true)',
                'datestamp': 'Date (DDMMYY)',
                'mag_variation': 'Magnetic Variation (degrees)',
                'mode_indicator': 'Mode Indicator (A/D/E/N)'
            }
        },
        'GSA': {
            'sentence_type': 'GPS DOP and Active Satellites',
            'fields': {
                'select_mode': 'Selection Mode (A=auto, M=manual)',
                'fix_type': 'Fix Type (1=no, 2=2D, 3=3D)',
                'sv_id1-12': 'Satellite IDs in Use (up to 12)',
                'pdop': 'Position Dilution of Precision (PDOP)',
                'hdop': 'Horizontal Dilution of Precision (HDOP)',
                'vdop': 'Vertical Dilution of Precision (VDOP)'
            }
        },
        'GSV': {
            'sentence_type': 'Satellites in View',
            'fields': {
                'msg_num': 'Message Number',
                'msg_total': 'Total Messages',
                'sv_id': 'Satellite ID',
                'elevation': 'Elevation (degrees)',
                'azimuth': 'Azimuth (degrees)',
                'signal_strength': 'Signal Strength / SNR (dB-Hz)'
            }
        },
        'VTG': {
            'sentence_type': 'Track Made Good and Ground Speed',
            'fields': {
                'true_track': 'Track True (degrees)',
                'mag_track': 'Track Magnetic (degrees)',
                'spd_over_grnd_kts': 'Speed over Ground (knots)',
                'spd_over_grnd_kmh': 'Speed over Ground (km/h)',
                'mode_indicator': 'Mode Indicator (A/D/E/N)'
            }
        },
        'GLL': {
            'sentence_type': 'Geographic Position',
            'fields': {
                'latitude': 'Latitude (degrees)',
                'lat_dir': 'Latitude Direction (N/S)',
                'longitude': 'Longitude (degrees)',
                'lon_dir': 'Longitude Direction (E/W)',
                'timestamp': 'UTC Time (HH:MM:SS.ss)',
                'status': 'Status (A=valid, V=invalid)',
                'mode_indicator': 'Mode Indicator (A/D/E/N)'
            }
        },
        'GBS': {
            'sentence_type': 'RAIM Fault Detection (Error Estimates)',
            'fields': {
                'timestamp': 'UTC Time (HH:MM:SS.ss)',
                'lat_err': 'Latitude Error (meters)',
                'lon_err': 'Longitude Error (meters)',
                'alt_err': 'Altitude Error (meters)',
                'failed_sat_id': 'Failed Satellite ID',
                'integrity_monitor': 'Integrity Monitor'
            }
        }
    }
    
    def __init__(self, port, baudrate=9600, timeout=1):
        """Initialize GPS connection"""
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser = None
        self.metadata_received = {}
        
    def connect(self):
        """Connect to GPS device"""
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            print(f"✓ Connected to {self.port} at {self.baudrate} baud")
            return True
        except Exception as e:
            print(f"✗ Failed to connect: {e}")
            return False
    
    def extract_metadata(self, line):
        """Extract metadata from NMEA sentence"""
        try:
            msg = pynmea2.parse(line)
            sentence_type = msg.sentence_type
            
            if sentence_type not in self.metadata_received:
                self.metadata_received[sentence_type] = {}
            
            # Extract all fields
            for attr in dir(msg):
                if not attr.startswith('_'):
                    try:
                        value = getattr(msg, attr)
                        if not callable(value) and value is not None and value != '':
                            self.metadata_received[sentence_type][attr] = value
                    except:
                        pass
        except:
            pass
    
    def read_samples(self, duration=30):
        """Read GPS data samples"""
        print(f"\nScanning for metadata for {duration} seconds...")
        print("-" * 70)
        
        start_time = time.time()
        received_sentences = set()
        
        while (time.time() - start_time) < duration:
            if self.ser.in_waiting:
                try:
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if line.startswith('$'):
                        parts = line[1:6]
                        if parts not in received_sentences:
                            received_sentences.add(parts)
                            print(f"✓ Received {parts} sentence")
                        self.extract_metadata(line)
                except:
                    pass
            time.sleep(0.1)
        
        print("-" * 70)
        return received_sentences
    
    def display_metadata_map(self):
        """Display metadata reference map"""
        print("\n" + "=" * 70)
        print("NEO-6M GPS RECEIVER - METADATA REFERENCE")
        print("=" * 70)
        
        for sentence_type, info in sorted(self.METADATA_MAP.items()):
            print(f"\n📊 {sentence_type} - {info['sentence_type']}")
            print("-" * 70)
            for field_name, field_desc in info['fields'].items():
                print(f"  • {field_name:<20} : {field_desc}")
    
    def display_extracted_data(self):
        """Display extracted metadata"""
        if not self.metadata_received:
            print("\n❌ No metadata received!")
            return
        
        print("\n" + "=" * 70)
        print("RECEIVED GPS METADATA")
        print("=" * 70)
        
        for sentence_type in sorted(self.metadata_received.keys()):
            fields = self.metadata_received[sentence_type]
            if fields:
                print(f"\n📊 {sentence_type} Sentence:")
                print("-" * 70)
                for field_name, value in sorted(fields.items()):
                    print(f"  {field_name:<30} : {value}")
    
    def export_json(self, filename=None):
        """Export metadata as JSON"""
        if not filename:
            filename = f"gps_metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        data = {
            'timestamp': datetime.now().isoformat(),
            'connection': {
                'port': self.port,
                'baudrate': self.baudrate
            },
            'metadata': self.metadata_received
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        print(f"\n✓ Metadata exported to {filename}")
        return filename
    
    def display_summary(self):
        """Display summary of all available metadata"""
        print("\n" + "=" * 70)
        print("METADATA SUMMARY")
        print("=" * 70)
        
        total_fields = 0
        print("\nAvailable NMEA Sentence Types:")
        print("-" * 70)
        
        for sentence_type in sorted(self.metadata_received.keys()):
            field_count = len(self.metadata_received[sentence_type])
            total_fields += field_count
            print(f"  • {sentence_type:<5} : {field_count:>2} fields")
        
        print("-" * 70)
        print(f"Total metadata fields received: {total_fields}")
    
    def close(self):
        """Close serial connection"""
        if self.ser:
            self.ser.close()


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='NEO-6M GPS Receiver Metadata Extractor',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument('port', nargs='?', help='Serial port (e.g., COM5, /dev/ttyUSB0)')
    parser.add_argument('-b', '--baudrate', type=int, default=9600, help='Baud rate (default: 9600)')
    parser.add_argument('-d', '--duration', type=int, default=30, help='Sampling duration in seconds (default: 30)')
    parser.add_argument('-o', '--output', help='Export metadata to JSON file')
    parser.add_argument('-m', '--map-only', action='store_true', help='Show metadata reference map only')
    
    args = parser.parse_args()
    
    # If no port specified, find available ports
    if not args.port:
        print("Available Serial Ports:")
        ports = []
        for i in range(1, 256):
            try:
                s = serial.Serial(f'COM{i}', timeout=0.1)
                ports.append(f'COM{i}')
                s.close()
            except:
                pass
        
        if not ports:
            print("  No ports found")
            sys.exit(1)
        
        for i, port in enumerate(ports, 1):
            print(f"  {i}. {port}")
        
        choice = input(f"Select port (1-{len(ports)}): ").strip()
        try:
            args.port = ports[int(choice) - 1]
        except:
            print("Invalid selection")
            sys.exit(1)
    
    # Create extractor
    extractor = GPSMetadataExtractor(args.port, args.baudrate)
    
    # Show metadata reference map
    extractor.display_metadata_map()
    
    if args.map_only:
        return
    
    # Connect and read data
    if not extractor.connect():
        sys.exit(1)
    
    try:
        extractor.read_samples(args.duration)
        extractor.display_extracted_data()
        extractor.display_summary()
        
        # Export if requested
        if args.output:
            extractor.export_json(args.output)
        else:
            extractor.export_json()
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    
    finally:
        extractor.close()
        print("\n✓ Connection closed")


if __name__ == "__main__":
    main()
