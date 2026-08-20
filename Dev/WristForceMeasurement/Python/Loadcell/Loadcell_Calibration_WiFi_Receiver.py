import socket
import signal
import sys
import csv         
import os
from pynput import keyboard
import time
import struct

############## WiFi UDP Receiver ##############
# Server configuration
UDP_IP = "192.168.4.3"  # listen on all interfaces
UDP_PORT = 12345       # must match ESP32 sender port

# Create socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# Optional: allow re-binding immediately after program exit
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
# Bind socket
sock.bind((UDP_IP, UDP_PORT))
def cleanup(signal_received=None, frame=None):
    print("\nCleaning up and exiting...")
    sock.close()  # Close the socket
    sys.exit(0)
# Catch Ctrl+C and other termination signals
signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)
###############################################

# Data storage
# Open Data/index.txt to get the latest filename index
id = open('Data/Loadcell/loadcell_data_index.txt', 'r').read().strip()
if id == '':
    id = '0'
else:
    id = id.strip()
    # increment data index for next time
    with open('Data/Loadcell/loadcell_data_index.txt', 'w') as f:
        f.write(str(int(id) + 1))



# Create a new filename using the index
filename = f'Data/Loadcell/loadcell_data_{id}.csv'
# Increment the index and save it back to index.txt
new_id = str(int(id) + 1)
F_list = []
latest_value = None
record_request = False

def on_press(key):
    global record_request

    if key == keyboard.Key.space:
        record_request = True   # request one sample

    if key == keyboard.Key.esc:
        print("Exiting...")
        print("All data:", F_list)
        return False  # Stop listener
# Start keyboard listener (background thread)
listener = keyboard.Listener(on_press=on_press)
listener.start()

def save_list_to_csv(file_path, data_list):
    # Ensure the Data directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, mode='w', newline='') as file:
        writer = csv.writer(file)
        for item in data_list:
            writer.writerow([item])  # Write each item in a new row
    

# Register cleanup function to save data on exit
try:
    while True:
        data, addr = sock.recvfrom(1024)   # receive UDP data
        # latest_value = data.decode("utf-8").strip()
        if len(data) == 12:
            timestamp, force = struct.unpack('<qf', data)
            print(f"Time: {timestamp} us | Loadcell: {force:.2f}")
        else:
            print(f"Received unexpected packet size: {len(data)} bytes")
        
        # Record ONLY if space was pressed
        if record_request:
            F_list.append(latest_value)
            print("Recorded:", latest_value)
            record_request = False   # reset after one sample
        
        

finally:
    # Save in a csv file in Data/ folder
    csv_filename = f'Data/Loadcell/loadcell_data_{id}.csv'
    save_list_to_csv(csv_filename, F_list)
    cleanup()
