import serial
import csv
import time

PORT = "/dev/ttyACM0"
BAUD = 9600
CSV_FILE = "as7265x_data.csv"

ser = serial.Serial(PORT, BAUD, timeout=2)
time.sleep(2)

# Open CSV file
csv_file = open(CSV_FILE, "a", newline="")
writer = csv.writer(csv_file)

# Read and write header once
header = ser.readline().decode().strip()
if header.startswith("A,"):
    writer.writerow(header.split(","))
    csv_file.flush()

print("\n--- AS7265x Manual Logger ---")
print("Press 'r' + ENTER → record reading")
print("Press 'q' + ENTER → quit\n")

while True:
    key = input("> ").strip().lower()

    if key == "r":
        ser.write(b"READ\n")
        line = ser.readline().decode().strip()

        if line and not line.startswith("ERROR"):
            values = line.split(",")
            writer.writerow(values)
            csv_file.flush()
            print("Recorded:", values)
        else:
            print("Read failed")

    elif key == "q":
        print("Exiting...")
        break

    else:
        print("Unknown command. Use 'r' or 'q'.")

csv_file.close()
ser.close()
