#!/usr/bin/env python3
"""
Fruit Spectroscopy Scanner - Supervised Learning Dataset Collection
Captures angle-based readings with quality labels
"""

import serial
import csv
import time
import sys
import os

PORT = "/dev/cu.usbmodem101"
BAUD = 9600
SCAN_DIRECTORY = "fruit_scans"

QUALITY_LABELS = {
    "1": "good",
    "2": "bad",
    "3": "ripe",
    "4": "unripe",
    "5": "overripe",
    "6": "infected",
    "7": "bruised"
}

def get_quality_label():
    """Get quality label from user"""
    print("\nQuality/Condition Labels:")
    print("  1. good       - Fresh, healthy fruit")
    print("  2. bad        - Spoiled or damaged")
    print("  3. ripe       - Perfectly ripe")
    print("  4. unripe     - Not yet ripe")
    print("  5. overripe   - Past optimal ripeness")
    print("  6. infected   - Bacterial/fungal infection")
    print("  7. bruised    - Physical damage")

    choice = input("\nSelect 1-7: ").strip()
    if choice in QUALITY_LABELS:
        return QUALITY_LABELS[choice]
    else:
        print("Invalid choice. Using 'good'")
        return "good"

def capture_single_angle(fruit_name, fruit_id, quality, angle):
    """Capture a single angle reading with quality label"""

    fruit_folder = os.path.join(SCAN_DIRECTORY, fruit_name)
    csv_file_name = f"{fruit_name}_{fruit_id}_{quality}"
    csv_file_path = os.path.join(fruit_folder, f"{csv_file_name}.csv")

    # Create folder if needed
    os.makedirs(fruit_folder, exist_ok=True)

    # Initialize CSV if new
    if not os.path.exists(csv_file_path):
        with open(csv_file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'R', 'I', 'S', 'J', 'T', 'U', 'V', 'W', 'K', 'L'])

    # Connect to sensor
    try:
        ser = serial.Serial(PORT, BAUD, timeout=2)
        time.sleep(2)
    except:
        print("✗ Error: Could not connect to sensor")
        return False

    try:
        # Capture reading (retry if header)
        for attempt in range(3):
            ser.write(b"READ\n")
            time.sleep(0.5)
            line = ser.readline().decode(errors='ignore').strip()

            # Skip header
            if line.startswith("A,B,C") or line.startswith("ERROR"):
                continue

            if not line:
                continue

            # Valid data found
            values = line.split(",")

            # Append to CSV
            with open(csv_file_path, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(values)

            ser.close()

            # Print result
            print(f"✓ Reading captured for {angle}°")
            print(f"  Data: {','.join(values[:3])}... ({len(values)} channels)")
            return True

        # All attempts failed
        ser.close()
        return False

    except Exception as e:
        ser.close()
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python3 capture_single.py <fruit_name> <fruit_id> <quality> <angle>")
        sys.exit(1)

    fruit_name = sys.argv[1]
    fruit_id = sys.argv[2]
    quality = sys.argv[3]
    angle = sys.argv[4]

    success = capture_single_angle(fruit_name, fruit_id, quality, angle)
    sys.exit(0 if success else 1)
