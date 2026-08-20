#!/usr/bin/env python3
from pathlib import Path
# Changed to your primary rosbag2csv_converter module
from rosbag2csv_converter_mmg import ROSBag2CSVConverter

# 1. Setup paths robustly using pathlib objects instead of strings
base_dir = Path(__file__).resolve().parents[2]
# Updated path to drill down directly into the MMG bag sub-directory
bag_directory = base_dir / "ros_ws" / "bags" / "MMG_Bursts_Dataset1"
csv_directory = base_dir / "Data" / "WristOscillations_MMG" / "MMG_Bursts_Dataset1" 

# Configuration Flags
convert_all = False       # Set to False to actively filter by prefix
overwrite_existing = True # Set to True to overwrite existing CSV files
set_name = "abdullah"     # The specific prefix to match when convert_all is False

# Ensure target CSV output directory exists before writing to it
csv_directory.mkdir(parents=True, exist_ok=True)

# 2. Iterate through target bag directories
for bag_folder in bag_directory.iterdir():
    if bag_folder.is_dir():
        bag_name = bag_folder.name
        bag_path = str(bag_folder)
        
        # --- FIXED FILTER LOGIC ---
        # If we are NOT converting all, skip folders that don't match our prefix
        if not convert_all and not bag_name.startswith(set_name):
            continue  # Drop out early and proceed to the next folder
            
        # Construct output file path safely using pathlib
        csv_filepath = csv_directory / f"{bag_name}.csv"
        
        # Check if file exists or if we are explicitly forced to overwrite it
        if not csv_filepath.exists() or overwrite_existing:
            print(f"Processing: {bag_name} -> Saving to: {csv_filepath.name}")
            
            # Pass string paths down to your converter utility
            ROSBag2CSVConverter(bag_path, str(csv_filepath))
        else:
            print(f"Skipping: {bag_name} (CSV already exists)")