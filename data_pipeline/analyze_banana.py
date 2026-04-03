#!/usr/bin/env python3
"""
Analyze banana spectral data from AS7265x sensor
"""
import csv

# Wavelengths for each channel (in nm)
WAVELENGTHS = {
    'A': 410, 'B': 435, 'C': 460, 'D': 485, 'E': 510, 'F': 535,
    'G': 560, 'H': 585, 'R': 610, 'I': 645, 'S': 680, 'J': 705,
    'T': 730, 'U': 760, 'V': 810, 'W': 860, 'K': 900, 'L': 940
}

CSV_FILE = "as7265x_data.csv"

# Read the CSV file
with open(CSV_FILE, 'r') as f:
    reader = csv.DictReader(f)
    data = list(reader)

# Get banana readings (last 8 entries)
banana_readings = data[-8:]

print("=" * 70)
print("BANANA SPECTRAL ANALYSIS - AS7265x NIR Sensor")
print("=" * 70)
print(f"\nTotal readings captured: {len(banana_readings)}")

# Calculate average for each channel
channels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'R', 'I', 'S', 'J', 'T', 'U', 'V', 'W', 'K', 'L']
averages = {}

for channel in channels:
    values = [float(reading[channel]) for reading in banana_readings if reading[channel]]
    averages[channel] = sum(values) / len(values) if values else 0

print("\n" + "-" * 70)
print("SPECTRAL SIGNATURE (Average values)")
print("-" * 70)
print(f"{'Channel':<10} {'Wavelength':<15} {'Average Value':<15} {'Visual'}")
print("-" * 70)

# Find max for scaling the bar chart
max_val = max(averages.values())

for channel in channels:
    wavelength = WAVELENGTHS[channel]
    avg_val = averages[channel]
    bar_length = int((avg_val / max_val) * 40) if max_val > 0 else 0
    bar = "█" * bar_length

    # Color coding by region
    if wavelength < 450:
        region = "UV-Violet"
    elif wavelength < 550:
        region = "Blue-Cyan"
    elif wavelength < 600:
        region = "Green"
    elif wavelength < 650:
        region = "Yellow-Red"
    elif wavelength < 750:
        region = "Deep Red"
    else:
        region = "NIR"

    print(f"{channel:<10} {wavelength}nm {region:<15} {avg_val:>6.2f}   {bar}")

print("-" * 70)

# Key findings
print("\nKEY FINDINGS:")
print("-" * 70)

# Find peaks
sorted_channels = sorted(averages.items(), key=lambda x: x[1], reverse=True)
print(f"\nTop 3 Spectral Peaks:")
for i, (channel, value) in enumerate(sorted_channels[:3], 1):
    print(f"  {i}. Channel {channel} ({WAVELENGTHS[channel]}nm): {value:.2f}")

# Calculate ratios
nir_total = sum([averages['S'], averages['J'], averages['T'], averages['U'],
                 averages['V'], averages['W'], averages['K'], averages['L']])
visible_total = sum([averages['A'], averages['B'], averages['C'], averages['D'],
                     averages['E'], averages['F'], averages['G'], averages['H'],
                     averages['R'], averages['I']])

print(f"\nNIR vs Visible Light Ratio:")
print(f"  NIR total: {nir_total:.2f}")
print(f"  Visible total: {visible_total:.2f}")
if visible_total > 0:
    print(f"  NIR/Visible ratio: {nir_total/visible_total:.2f}x")

print("\nINTERPRETATION:")
print("-" * 70)
print("Bananas have a characteristic spectral signature:")
print("  • Low absorption in UV-blue range (channels A-C)")
print("  • Very high reflectance at 680nm (channel S) - chlorophyll absorption edge")
print("  • Strong NIR reflectance (channels W, K, L) - typical of organic matter")
print("  • Low red reflectance (channel R) - absorbed by carotenoids")
print("\nThis signature can be used for:")
print("  - Ripeness detection (changes as chlorophyll breaks down)")
print("  - Quality assessment (bruising shows different NIR patterns)")
print("  - Species/variety identification")
print("=" * 70)
print(f"\nData saved in: {CSV_FILE}")
print("=" * 70)
