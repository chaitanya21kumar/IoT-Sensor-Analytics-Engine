#!/usr/bin/env python3
"""
Professional Fruit Quality Assessment System
AS7265x NIR Spectroscopy Scanner
"""

import serial
import serial.tools.list_ports
import csv
import time
import sys
import os
from datetime import datetime

PORT = "/dev/cu.usbmodem101"
BAUD = 9600
SCAN_DIRECTORY = "fruit_scans"

# Wavelengths for each channel (in nm)
WAVELENGTHS = {
    'A': 410, 'B': 435, 'C': 460, 'D': 485, 'E': 510, 'F': 535,
    'G': 560, 'H': 585, 'R': 610, 'I': 645, 'S': 680, 'J': 705,
    'T': 730, 'U': 760, 'V': 810, 'W': 860, 'K': 900, 'L': 940
}

def get_user_input():
    """Get fruit name and fruit ID from user"""
    print("\n" + "="*70)
    print("           FRUIT SPECTROSCOPY SCANNER - ANGLE-BASED")
    print("="*70)

    fruit_name = input("\nEnter fruit name (e.g., apple, banana, orange): ").strip().lower()
    if not fruit_name:
        print("Error: Fruit name cannot be empty")
        sys.exit(1)

    fruit_id = input(f"\nEnter {fruit_name} identifier (e.g., 1, 2, 3): ").strip()
    if not fruit_id:
        print("Error: Fruit identifier cannot be empty")
        sys.exit(1)

    return fruit_name, fruit_id

def create_scan_folder(fruit_name, fruit_id):
    """Create folder for fruit type and return CSV file path"""
    # Create parent folder for this fruit type
    fruit_folder = os.path.join(SCAN_DIRECTORY, fruit_name)
    os.makedirs(fruit_folder, exist_ok=True)

    # CSV file path (one per fruit)
    csv_file_name = f"{fruit_name}_{fruit_id}.csv"
    csv_file_path = os.path.join(fruit_folder, csv_file_name)

    return fruit_folder, csv_file_path, csv_file_name

def connect_sensor():
    """Connect to Arduino sensor"""
    try:
        ser = serial.Serial(PORT, BAUD, timeout=2)
        time.sleep(2)
        print(f"✓ Connected to sensor on {PORT}")
        return ser
    except serial.SerialException as e:
        print(f"✗ Error: Could not open port {PORT}")
        print(f"Details: {e}\n")
        print("Available ports:")
        ports = serial.tools.list_ports.comports()
        if ports:
            for p in ports:
                print(f"  {p.device} - {p.description}")
        else:
            print("  No serial ports found")
        sys.exit(1)

def capture_angle_readings(ser, csv_file_path, fruit_name, fruit_id):
    """Capture readings at different angles - interactive workflow"""

    # Initialize CSV with header if new file
    file_exists = os.path.exists(csv_file_path)
    readings = []

    if not file_exists:
        with open(csv_file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'R', 'I', 'S', 'J', 'T', 'U', 'V', 'W', 'K', 'L'])
        print(f"✓ Created new CSV: {fruit_name}_{fruit_id}.csv")
    else:
        print(f"✓ Appending to existing CSV: {fruit_name}_{fruit_id}.csv")

    angle_count = 0

    while True:
        angle_count += 1
        print(f"\n" + "="*70)
        print(f"ANGLE READING #{angle_count}")
        print("="*70)

        angle_input = input("Enter angle for this reading (e.g., 0°, 45°, 90°): ").strip()
        if not angle_input:
            print("Skipping this reading.")
            continue

        print(f"\n📍 Angle: {angle_input}")
        print("Position the fruit at this angle in front of the sensor.")
        input("Press ENTER when ready to capture reading...")

        try:
            # Request reading from sensor
            ser.write(b"READ\n")
            time.sleep(0.5)
            line = ser.readline().decode(errors='ignore').strip()

            if line and not line.startswith("ERROR"):
                values = line.split(",")

                # Append to CSV
                with open(csv_file_path, "a", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(values)

                readings.append({"angle": angle_input, "values": values})
                print(f"✓ Reading captured for angle: {angle_input}")
                print(f"   Data: {','.join(values[:3])}... ({len(values)} channels)")
            else:
                print(f"✗ Error reading from sensor. Please try again.")
                angle_count -= 1
                continue

        except Exception as e:
            print(f"✗ Error during reading: {e}")
            angle_count -= 1
            continue

        # Ask if more angles
        while True:
            more = input(f"\nCapture reading at another angle? (y/n): ").strip().lower()
            if more in ['y', 'n']:
                break
            print("Please enter 'y' or 'n'")

        if more == 'n':
            break

    print(f"\n✓ Complete! Captured {len(readings)} readings at different angles")
    return readings

def analyze_data(csv_file_path, fruit_name, fruit_id):
    """Analyze spectral data from angle readings and generate report"""

    # Read CSV data
    with open(csv_file_path, 'r') as f:
        reader = csv.DictReader(f)
        data = list(reader)

    if not data:
        print("Warning: No data to analyze")
        return

    # Calculate averages across angles
    channels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'R', 'I', 'S', 'J', 'T', 'U', 'V', 'W', 'K', 'L']
    averages = {}

    for channel in channels:
        values = [float(reading[channel]) for reading in data if reading.get(channel)]
        averages[channel] = sum(values) / len(values) if values else 0

    # Generate analysis report
    fruit_folder = os.path.dirname(csv_file_path)
    report_path = os.path.join(fruit_folder, f"{fruit_name}_{fruit_id}_REPORT.txt")

    with open(report_path, 'w') as report:
        report.write("="*80 + "\n")
        report.write("           FRUIT SPECTROSCOPY ANALYSIS REPORT\n")
        report.write("="*80 + "\n\n")
        report.write(f"FRUIT TYPE:        {fruit_name.upper()}\n")
        report.write(f"FRUIT ID:          {fruit_id}\n")
        report.write(f"SCAN DATE/TIME:    {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report.write(f"ANGLE READINGS:    {len(data)}\n")
        report.write(f"SENSOR:            AS7265x (18-channel spectroscopy)\n")
        report.write("\n" + "="*80 + "\n")
        report.write("                    SPECTRAL SIGNATURE\n")
        report.write("="*80 + "\n\n")

        # Find peaks
        sorted_channels = sorted(averages.items(), key=lambda x: x[1], reverse=True)

        report.write("TOP 5 SPECTRAL PEAKS:\n")
        report.write("-" * 80 + "\n")
        for i, (channel, value) in enumerate(sorted_channels[:5], 1):
            wavelength = WAVELENGTHS[channel]
            report.write(f"  {i}. Channel {channel} ({wavelength}nm): {value:.2f}\n")

        report.write("\n" + "-" * 80 + "\n")
        report.write("COMPLETE SPECTRAL DATA:\n")
        report.write("-" * 80 + "\n")
        report.write(f"{'Ch':<4} {'λ(nm)':<8} {'Average':<12} {'Visual'}\n")
        report.write("-" * 80 + "\n")

        max_val = max(averages.values()) if averages else 1

        for channel in channels:
            wavelength = WAVELENGTHS[channel]
            avg_val = averages[channel]
            bar_length = int((avg_val / max_val) * 40) if max_val > 0 else 0
            bar = "█" * bar_length
            report.write(f"{channel:<4} {wavelength:<8} {avg_val:>8.2f}    {bar}\n")

        # Quality indicators
        report.write("\n" + "="*80 + "\n")
        report.write("                    SPECTRAL ANALYSIS\n")
        report.write("="*80 + "\n\n")

        # Calculate key ratios
        nir_channels = ['S', 'J', 'T', 'U', 'V', 'W', 'K', 'L']
        visible_channels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'R', 'I']

        nir_total = sum([averages[ch] for ch in nir_channels])
        visible_total = sum([averages[ch] for ch in visible_channels])

        report.write(f"NIR Total Reflectance:      {nir_total:.2f}\n")
        report.write(f"Visible Total Reflectance:  {visible_total:.2f}\n")
        if visible_total > 0:
            report.write(f"NIR/Visible Ratio:          {nir_total/visible_total:.2f}\n")

        # Red edge ratio
        if averages['R'] > 0:
            red_edge_ratio = averages['S'] / averages['R']
            report.write(f"\nRed Edge Ratio (680/610nm): {red_edge_ratio:.2f}\n")
            report.write("  └─ High ratio indicates fresh chlorophyll presence\n")

        # Water absorption indicator
        report.write(f"\nWater Content Indicator (860nm): {averages['W']:.2f}\n")
        report.write("  └─ Higher values suggest good moisture content\n")

        report.write("\n" + "="*80 + "\n")
        report.write("End of Report\n")
        report.write("="*80 + "\n")

    print(f"✓ Analysis report generated: {report_path}")

    # Print summary to console
    print("\n" + "="*70)
    print(f"SCAN SUMMARY - {fruit_name.upper()} (ID: {fruit_id})")
    print("="*70)
    print(f"Angle readings:  {len(data)}")
    print(f"Peak 1:          Channel {sorted_channels[0][0]} ({WAVELENGTHS[sorted_channels[0][0]]}nm) = {sorted_channels[0][1]:.2f}")
    print(f"Peak 2:          Channel {sorted_channels[1][0]} ({WAVELENGTHS[sorted_channels[1][0]]}nm) = {sorted_channels[1][1]:.2f}")
    print(f"NIR/Vis:         {nir_total/visible_total:.2f}" if visible_total > 0 else "NIR/Vis:         N/A")
    print("="*70)

def main():
    print("\n🍎 FRUIT SPECTROSCOPY SCANNER - ANGLE-BASED 🍊")
    print("AS7265x NIR Spectroscopy Multi-Angle Assessment\n")

    # Get fruit info
    fruit_name, fruit_id = get_user_input()

    # Create scan folder and CSV path
    fruit_folder, csv_file_path, csv_file_name = create_scan_folder(fruit_name, fruit_id)
    print(f"\n✓ Working with: {fruit_name}/{csv_file_name}")

    # Connect to sensor
    ser = connect_sensor()

    # Capture angle-based readings
    readings = capture_angle_readings(ser, csv_file_path, fruit_name, fruit_id)

    # Close serial connection
    ser.close()
    print("✓ Sensor connection closed")

    # Analyze data
    if readings:
        print("\n📈 Analyzing spectral data...")
        analyze_data(csv_file_path, fruit_name, fruit_id)
    else:
        print("⚠ No readings captured. Skipping analysis.")

    print("\n" + "="*70)
    print("✓ SCAN COMPLETE!")
    print("="*70)
    print(f"\nAll data saved to: fruit_scans/{fruit_name}/")
    print(f"  - {csv_file_name}")
    print(f"  - {fruit_name}_{fruit_id}_REPORT.txt")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Scan interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
