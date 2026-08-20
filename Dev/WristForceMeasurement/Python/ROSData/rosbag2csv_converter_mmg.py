#!/usr/bin/env python3
import rosbag2_py
import pandas as pd
import numpy as np
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
from pathlib import Path

class ROSBag2CSVConverter:
    def __init__(self, bag_path, csv_filename):
        self.bag_path = bag_path
        self.csv_filename = csv_filename

        # ROSBAG2 Storage Engine Configuration
        storage_options = rosbag2_py.StorageOptions(uri=self.bag_path, storage_id='sqlite3')
        converter_options = rosbag2_py.ConverterOptions('', '')
        
        self.reader = rosbag2_py.SequentialReader()
        self.reader.open(storage_options, converter_options)
        
        self.topic_types = self.reader.get_all_topics_and_types()
        self.type_map = {topic.name: topic.type for topic in self.topic_types}

        # Initialise tracking dictionaries to collect data per topic
        self.collected_rows = {topic_name: [] for topic_name in self.type_map.keys()}

        self.converter()

    def converter(self):
        while self.reader.has_next():
            topic, raw_data, bag_t = self.reader.read_next()
            msg_type = get_message(self.type_map[topic])
            msg = deserialize_message(raw_data, msg_type)

            # Extract true hardware generation time instead of network receive time
            if hasattr(msg, 'header') and hasattr(msg.header, 'stamp'):
                arrival_time = msg.header.stamp.sec + (msg.header.stamp.nanosec * 1e-9)
            else:
                arrival_time = bag_t * 1e-9  

            row = {
                'arrival_time': arrival_time
            }

            # Dynamically extract fields while ignoring headers
            for field in msg.__slots__:
                clean_field = field.lstrip('_') 
                
                if clean_field in ['header', 'arrival_time']:
                    continue
                
                value = getattr(msg, field)
                
                if isinstance(value, (list, np.ndarray, tuple)):
                    for idx, val in enumerate(value):
                        row[f"{clean_field}_{idx+1}"] = val
                else:
                    row[clean_field] = value

            if topic in self.collected_rows:
                self.collected_rows[topic].append(row)

        dfs = {}
        for topic_name, rows in self.collected_rows.items():
            if rows:
                dfs[topic_name] = pd.DataFrame(rows).sort_values("arrival_time")

        if not dfs:
            print("Warning: No valid topic messages parsed or found in bag.")
            return

        # --- SAFELY MERGE STREAMS ON ARRIVAL TIME ---
        processed_dfs = []
        for topic_name, df in dfs.items():
            clean_suffix = topic_name.replace("/", "_").strip("_")
            
            rename_map = {
                col: f"{col}_{clean_suffix}" 
                for col in df.columns if col != 'arrival_time'
            }
            df_renamed = df.rename(columns=rename_map)
            processed_dfs.append(df_renamed)

        # Outer concatenate all dataframes
        final_df = pd.concat(processed_dfs, ignore_index=True)

        # Sort chronologically by the universal timeline
        final_df = final_df.sort_values(by="arrival_time").reset_index(drop=True)

        # Forward-fill to propagate the latest known values across the timeline
        final_df = final_df.ffill()

        # --- THE STRICT DROP ---
        # Instead of back-filling, drop any rows that still contain NaNs
        # This removes the startup period where not all sensors were active
        initial_len = len(final_df)
        final_df = final_df.dropna().reset_index(drop=True)
        dropped_count = initial_len - len(final_df)
        
        if dropped_count > 0:
            print(f"Trimmed {dropped_count} incomplete startup/shutdown rows where not all sensors were present.")

        # Save out to designated directory path target
        final_df.to_csv(self.csv_filename, index=False)
        print(f"Successfully processed and generated: {self.csv_filename}")

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[2]
    bag_name = "abdullah_20260611_101250" 
    
    bag_path = str(base_dir / "ros_ws" / "bags" / bag_name)
    csv_directory = base_dir / "Data" / "WristOscillations_MMG" / "AbdullahStiff" / "Test"
    
    # Ensure targets exist
    csv_directory.mkdir(parents=True, exist_ok=True)
    csv_filename = str(csv_directory / f"{bag_name}.csv")

    converter = ROSBag2CSVConverter(bag_path, csv_filename)


