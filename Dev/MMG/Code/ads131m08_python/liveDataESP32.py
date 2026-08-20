import serial
import struct
import time
import matplotlib.pyplot as plt
from collections import deque

PORT = "/dev/cu.usbserial-110"
BAUDRATE = 115200

NUM_CHANNELS = 8
SYNC_WORD = 0xAA55

ser = serial.Serial(PORT, BAUDRATE, timeout=1)

# buffers
t_data = deque(maxlen=500)
y_data = [deque(maxlen=500) for _ in range(NUM_CHANNELS)]

start_time = time.time()

plt.ion()
fig, ax = plt.subplots()
lines = [ax.plot([], [])[0] for _ in range(NUM_CHANNELS)]

ax.set_title("ADS1256 Binary Stream")
ax.set_xlabel("Time (s)")
ax.set_ylabel("ADC counts")

FRAME_SIZE = 2 + 4 * NUM_CHANNELS  # 34 bytes

def read_frame():
    """Synchronised binary frame reader"""

    while True:
        # search sync word
        b = ser.read(2)
        if len(b) < 2:
            return None

        sync = struct.unpack('<H', b)[0]

        if sync == SYNC_WORD:
            data = ser.read(4 * NUM_CHANNELS)
            if len(data) != 4 * NUM_CHANNELS:
                return None

            values = struct.unpack('<' + 'i' * NUM_CHANNELS, data)
            return values


print("Running...")

while True:

    vals = read_frame()
    if vals is None:
        continue

    t = time.time() - start_time
    t_data.append(t)

    for i in range(NUM_CHANNELS):
        y_data[i].append(vals[i])

    # update plot (throttled)
    if len(t_data) % 5 == 0:

        for i in range(NUM_CHANNELS):
            lines[i].set_data(t_data, y_data[i])

        ax.relim()
        ax.autoscale_view()

        plt.pause(0.001)