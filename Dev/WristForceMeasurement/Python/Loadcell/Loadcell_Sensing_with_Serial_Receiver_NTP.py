import serial # pyserial library for serial communication
import struct
import csv
import os


###############################################
# Replace with your ESP32 port
ser = serial.Serial('/dev/tty.usbserial-10', 115200, timeout=1)

# The struct format: 
# B = unsigned char (1 byte for startByte)
# q = long long (8 bytes for timestamp)
# f = float (4 bytes for force)
packet_format = '<Bqiff'
packet_size = struct.calcsize(packet_format) 

print("Reading Serial Data...")
# Data storage
# Open Data/index.txt to get the latest filename index
id = open('Data/loadcell_data_index.txt', 'r').read().strip()
if id == '':
    id = '0'
# Increment the index for the next file
with open('Data/loadcell_data_index.txt', 'w') as index_file:
    index_file.write(str(int(id) + 1))

# Create a new filename using the index
filename = f'Data/loadcell_data_{id}.csv'
# Increment the index and save it back to index.txt
new_id = str(int(id) + 1)
F_list = []
Angle_List = []

def save_list_to_csv(file_path, data_list):
    # Ensure the Data directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        for item in data_list:
            writer.writerow([item])  # Write each item in a new row
    

# Register cleanup function to save data on exit
def save_on_exit(signal_received=None, frame=None):
    print("\nSaving data to CSV...")
    # Save F and Angle lists to same CSV file
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Force', 'Angle'])  # Write header
        for f, angle in zip(F_list, Angle_List):
            writer.writerow([f, angle])  # Write each force and angle pair in a new row
    print(f"Data saved to {filename}")
    exit(0)

try:
    while True:
       if ser.read(1) == b'\xAA':
           remaining_bytes = ser.read(packet_size - 1)
           if len(remaining_bytes) == packet_size - 1:
                full_buffer = b'\xAA' + remaining_bytes
                start, sec, usec, force, angle = struct.unpack(packet_format, full_buffer)
                timestamp = sec + (usec / 1000000.0)
                print(f"Time: {timestamp}, Force: {force}, Angle: {angle}")
                F_list.append(force)
                Angle_List.append(angle)


except KeyboardInterrupt:
    save_on_exit()


