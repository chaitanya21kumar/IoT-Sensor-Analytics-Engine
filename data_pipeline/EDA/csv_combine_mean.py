import os
import pandas as pd

BASE_DIR = r"C:\Users\Stuti\Desktop\Projects\edp\edp\fruit_scans\apple"

output_rows = []

for root, dirs, files in os.walk(BASE_DIR):
    for file in files:
        if file.endswith("_data.csv"):
            csv_path = os.path.join(root, file)

            # Read spectral data
            df = pd.read_csv(csv_path)

            # Average each wavelength column
            avg_series = df.mean()

            # Convert to one-row dataframe
            avg_df = avg_series.to_frame().T

            # Extract metadata from folder name
            folder_name = os.path.basename(root)
            parts = folder_name.split("_")

            avg_df["fruit"] = parts[0]            # apple
            avg_df["quality_label"] = parts[1]    # good
            avg_df["scan_date"] = parts[2]
            avg_df["scan_time"] = parts[3]
            avg_df["scan_id"] = parts[4]
            avg_df["scan_folder"] = folder_name

            output_rows.append(avg_df)

# Merge all scans into one dataframe
final_df = pd.concat(output_rows, ignore_index=True)

# Save result
final_df.to_csv("apples.csv", index=False)

print("Saved apples.csv with shape:", final_df.shape)
