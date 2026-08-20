import socket
import struct

# Network Configuration
UDP_IP = "0.0.0.0"  # Listen on all local network interfaces
UDP_PORT = 12345
PACKET_FORMAT = "=BB8HB"  # For 2 start bytes [BB] + 16bit unsigned integer measurements [8H] + 1 byte checksum [B]
PACKET_SIZE = struct.calcsize(PACKET_FORMAT)
BUFFER_SIZE = 1024  # Size of the buffer for receiving UDP packets

# Initialize UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

try:
    while True:
        # Read incoming network packet
        data, addr = sock.recvfrom(BUFFER_SIZE) 

        # Verify packet size
        if len(data) == PACKET_SIZE:
            # Unpack the packet according to the defined structure (PACKET_FORMAT)
            unpacked = struct.unpack(PACKET_FORMAT, data)
            
            # Packet headers
            start_1 = unpacked[0]
            start_2 = unpacked[1]
            # Sensor data (8 channels)
            sensor_data = list(unpacked[2:10])
            # Checksum byte
            received_checksum = unpacked[10]
            
            # Validate Header Markers
            if start_1 == 0xAA and start_2 == 0xBB:
                # Optional: Validate checksum
                calc_checksum = 0
                for val in sensor_data:
                    calc_checksum ^= (val & 0xFF)
                    calc_checksum ^= ((val >> 8) & 0xFF)
                
                if calc_checksum == received_checksum:
                    print(f"Channels: {sensor_data}")
                else:
                    print("Data corrupted: Checksum mismatch")
            else:
                print("Misaligned packet: Invalid start markers")
        else:
            print(f"Unexpected packet size received: {len(data)} bytes")

except KeyboardInterrupt:
    print("\nStopping receiver.")
    sock.close()