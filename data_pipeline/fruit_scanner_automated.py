#!/usr/bin/env python3
"""
Automated Fruit Spectroscopy Scanner - Angle-Based
Complete workflow controlled by the script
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

def capture_angle_readings_automated(ser, csv_file_path, fruit_name, fruit_id, angles):
    """Capture readings at predefined angles - fully automated"""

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

    print(f"\n📍 Will capture {len(angles)} readings at angles: {', '.join(angles)}")
    print("="*70)

    for angle_num, angle in enumerate(angles, 1):
        print(f"\n[ANGLE {angle_num}/{len(angles)}]")
        print(f"Position {fruit_name}_{fruit_id} at angle: {angle}°")
        input("⏳ Press ENTER when fruit is positioned correctly...")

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

                readings.append({"angle": angle, "values": values})
                print(f"✓ Reading captured for {angle}°")
                print(f"  Data: {','.join(values[:3])}... ({len(values)} channels)")
            else:
                print(f"✗ Error reading from sensor. Retrying this angle...")
                angle_num -= 1
                continue

        except Exception as e:
            print(f"✗ Error during reading: {e}")
            continue

    print(f"\n" + "="*70)
    print(f"✓ Complete! Captured {len(readings)} readings at different angles")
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

        # Spectral analysis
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

    print(f"✓ Analysis report saved")

    # Print summary to console
    print("\n" + "="*70)
    print(f"SCAN SUMMARY - {fruit_name.upper()}_{fruit_id}")
    print("="*70)
    print(f"Angle readings:  {len(data)}")
    if len(sorted_channels) >= 2:
        print(f"Peak 1:          Channel {sorted_channels[0][0]} ({WAVELENGTHS[sorted_channels[0][0]]}nm) = {sorted_channels[0][1]:.2f}")
        print(f"Peak 2:          Channel {sorted_channels[1][0]} ({WAVELENGTHS[sorted_channels[1][0]]}nm) = {sorted_channels[1][1]:.2f}")
    print(f"NIR/Vis:         {nir_total/visible_total:.2f}" if visible_total > 0 else "NIR/Vis:         N/A")
    print("="*70)

def main():
    print("\n🍎 FRUIT SPECTROSCOPY SCANNER - AUTOMATED ANGLE-BASED 🍊")
    print("="*70)

    # Connect to sensor
    ser = connect_sensor()

    try:
        while True:
            print("\n" + "="*70)
            fruit_name = input("Enter fruit name (or 'done' to finish): ").strip().lower()

            if fruit_name == 'done':
                print("✓ All scans complete!")
                break

            if not fruit_name:
                print("Error: Fruit name cannot be empty")
                continue

            fruit_id = input(f"Enter {fruit_name} ID (e.g., 1, 2, 3): ").strip()
            if not fruit_id:
                print("Error: Fruit ID cannot be empty")
                continue

            # Create folder and CSV path
            fruit_folder = os.path.join(SCAN_DIRECTORY, fruit_name)
            os.makedirs(fruit_folder, exist_ok=True)
            csv_file_path = os.path.join(fruit_folder, f"{fruit_name}_{fruit_id}.csv")

            print(f"\n✓ Working with: {fruit_name}/{fruit_name}_{fruit_id}.csv")

            # Predefined angles
            angles = [0, 90, 180]  # You can change these

            print(f"\n🎯 Starting scan: {fruit_name}_{fruit_id}")
            print(f"   Angles: {angles}°\n")

            # Capture readings
            readings = capture_angle_readings_automated(ser, csv_file_path, fruit_name, fruit_id, angles)

            # Analyze data
            if readings:
                print("\n📈 Analyzing spectral data...")
                analyze_data(csv_file_path, fruit_name, fruit_id)
            else:
                print("⚠ No readings captured.")

            print("\n" + "="*70)
            print("✓ SCAN COMPLETE!")
            print(f"  Saved to: fruit_scans/{fruit_name}/{fruit_name}_{fruit_id}.csv")
            print("="*70)

    finally:
        ser.close()
        print("✓ Sensor connection closed")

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
