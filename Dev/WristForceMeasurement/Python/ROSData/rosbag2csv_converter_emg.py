import rosbag2_py
import pandas as pd
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message
from pathlib import Path
import matplotlib.pyplot as plt

# ROS2 bag file path and output CSV path
# bag_name = "abdullah_20260331_184034" # Change this to bag name
# bag_path = str(Path(__file__).resolve().parents[2] / "ros_ws" / "bags" / bag_name)
# csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG")
# csv_filename = f"{csv_directory}/{bag_name}.csv"

class ROSBag2CSVConverter:
    def __init__(self, bag_path, csv_filename):
        self.bag_path = bag_path
        self.csv_filename = csv_filename

        # ROSBAG2 Configuration
        storage_options = rosbag2_py.StorageOptions(uri=self.bag_path, storage_id='sqlite3')
        converter_options = rosbag2_py.ConverterOptions('', '')
        self.reader = rosbag2_py.SequentialReader()
        self.reader.open(storage_options, converter_options)
        self.topic_types = self.reader.get_all_topics_and_types()
        self.type_map = {topic.name: topic.type for topic in self.topic_types}

        # Read messages and convert to CSV
        self.emg_data = []
        self.force_angle_data = []
        

        self.converter()

    # Time header reader
    def time_to_sec(self, t):
        return t.sec + t.nanosec * 1e-9
    
    def converter(self):
        while self.reader.has_next():
            topic, raw_data, t = self.reader.read_next()
            msg_type = get_message(self.type_map[topic])
            msg = deserialize_message(raw_data, msg_type)

            source_time = None
            if hasattr(msg, "header"):
                source_time = self.time_to_sec(msg.header.stamp)
            arrival_time = t * 1e-9  

            # Example: extract simple fields (customise this!)
            row = {
                'topic': topic,
                'source_time': source_time,
                'arrival_time': arrival_time
            }

            # Dynamically extract fields
            for field in msg.__slots__:
                if field in ['_header']:  # Skip header if already processed
                    continue
                if field in ['_arrival_time']:
                    continue
                value = getattr(msg, field)
                row[field] = value

            if topic == "/emg_data":
                self.emg_data.append(row)
            elif topic == "/force_angle_data":
                self.force_angle_data.append(row)

        emg_df = pd.DataFrame(self.emg_data)
        force_angle_df = pd.DataFrame(self.force_angle_data)


        df = pd.merge_asof(emg_df.sort_values("source_time"),
                        force_angle_df.sort_values("source_time"),
                        on="source_time",
                        direction="backward")

        # Drop rows where any measurement column contains NaN
        df = df.dropna()

        df.to_csv(self.csv_filename, index=False)

        print("Saved to output.csv")


if __name__ == "__main__":
    bag_path = str(Path(__file__).resolve().parents[2] / "ros_ws" / "bags" / "EMG_Bursts_Dataset2" / "abdullahEMG_20260621_152137")
    csv_filename = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / "EMG_Bursts_Dataset2" / "abdullahEMG_20260621_152137.csv")

    converter = ROSBag2CSVConverter(bag_path, csv_filename)

    # Visualise
    df = pd.read_csv(csv_filename)

    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    # angle
    plt.plot(df['source_time'], df['_angle'], label='Angle', color='blue')
    plt.title('Angle Measurement')
    plt.xlabel('Time (s)')
    plt.ylabel('Angle (degrees)')
    plt.show()

    