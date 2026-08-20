import socket
import struct
import time
import math

PI = math.pi

# --- Configuration ---
# Replace this with the IP address printed in your Arduino Serial Monitor
ESP32_IP = "172.20.10.2" 
UDP_PORT = 12345

# Create a UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send_signals(sig1_norm, sig2_norm):
    """
    Takes two normalised signals (0.0 to 1.0), maps them to 0-255, 
    and sends them to the ESP32 with minimal overhead.
    """
    # Clamp values to strictly stay within 0.0 and 1.0 to prevent overflow
    sig1_norm = max(0.0, min(1.0, sig1_norm))
    sig2_norm = max(0.0, min(1.0, sig2_norm))

    # Map to 8-bit integers (155-255)
    val1 = int(sig1_norm * 100) + 155
    val2 = int(sig2_norm * 100) + 155

    # Pack into exactly 2 bytes ('B' stands for unsigned char)
    # This creates a tiny, fast payload
    payload = struct.pack('BB', val1, val2)
    
    # Send the packet
    sock.sendto(payload, (ESP32_IP, UDP_PORT))

# --- Example Usage ---
print(f"Streaming data to {ESP32_IP}:{UDP_PORT}...")
print("Press Ctrl+C to stop.")

try:
    t0 = time.time()  # Start time reference
    while True:
        # Generate dummy normalised signals (e.g., oscillating between 0.0 and 1.0)
        t = time.time() - t0  # Elapsed time in seconds
        f = 1.0  # Frequency in Hz
        w = 2 * math.pi * f  # Angular frequency

        signal_a = (math.sin(t*w) + 1.0) / 2.0
        signal_b = (math.sin(t*w + PI) + 1.0) / 2.0

        send_signals(signal_a, signal_b)

        # Sleep slightly to prevent flooding the router and causing buffer bloat.
        # 0.01s yields roughly 100 updates per second, which is plenty for most DAC needs.
        time.sleep(0.01) 
        
except KeyboardInterrupt:
    print("\nTransmission stopped.")
finally:
    sock.close()