from pathlib import Path
from Python.ROSData.rosbag2csv_converter_emg import ROSBag2CSVConverter
import os
import glob
import pandas as pd
import numpy as np

def concatenate_csv(directory, time_col="time"):
    # List of all csv files in the directory
    csv_files = sorted(glob.glob(os.path.join(directory, "*.csv")))
    Data = [] 
    time_offset = 0.0 # To combine the data
    time_dt = 0.0

    for file in csv_files:
        # Read the csv file
        df = pd.read_csv(file)
        # Remove offset
        df[time_col] = df[time_col] - df[time_col].iloc[0]
        # print("Before shift")
        # print(f"Time 0: {df[time_col].iloc[0]}, Time End: {df[time_col].iloc[-1]}")
        # Add offset from previous dataset
        df[time_col] = df[time_col] + time_offset
        time_dt = (df[time_col].iloc[1] - df[time_col].iloc[0])/2

        time_offset = df[time_col].iloc[-1] + time_dt
        # print("After shift")
        # print(f"Time 0: {df[time_col].iloc[0]}, Time End: {df[time_col].iloc[-1]}")

        # Add to the full dataset
        Data.append(df)

    # Concatenate all
    combined_df = pd.concat(Data, ignore_index=True)

    return combined_df


if __name__ == "__main__":
    set_name = "AbdullahStiff" # Name of experiment
    set_subname = "Train" # Set name: Train/Test

    # CSV directory and file name
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / set_name / set_subname )
    csv_filename = "combined/combined.csv"
    combined_csv_path = os.path.join(csv_directory, csv_filename)

    # Concatenate csv file
    combined_df = concatenate_csv(csv_directory, time_col="source_time")

    # Save as a csv
    combined_df.to_csv(combined_csv_path, index=False)

    print(f"Combined CSV saved to: {combined_csv_path}")