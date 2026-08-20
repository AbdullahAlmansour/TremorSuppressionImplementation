import serial
import time
import matplotlib.pyplot as plt
from collections import deque

# -------------------------
# CONFIG
# -------------------------
# PORT = "/dev/tty.usbmodem48CA433FD8582"
PORT = "/dev/tty.usbserial-110"
BAUDRATE = 115200

NUM_CHANNELS = 8
MAX_POINTS = 200

# DC removal tuning
alpha = 0.1

# Plot update rate
PLOT_EVERY = 5

# -------------------------
# SERIAL SETUP
# -------------------------
ser = serial.Serial(PORT, BAUDRATE, timeout=0.1)

start_time = time.time()

# Buffers
t_data = deque(maxlen=MAX_POINTS)
y_data = [deque(maxlen=MAX_POINTS) for _ in range(NUM_CHANNELS)]

# DC estimate per channel
dc_est = [0.0] * NUM_CHANNELS

# -------------------------
# PLOT SETUP
# -------------------------
plt.ion()
fig, ax = plt.subplots(figsize=(12, 6))

lines = []
for i in range(NUM_CHANNELS):
    line, = ax.plot([], [], label=f"Ch {i+1}")
    lines.append(line)

ax.set_xlabel("Time (s)")
ax.set_ylabel("Value (DC removed)")
ax.set_title("Real-time Serial Plot (16 Channels)")
ax.grid(True)

# Fixed y-range is MUCH faster than autoscaling
ax.set_ylim(-0.25, 0.25)

# Uncomment if you really want a legend
# ax.legend(loc="upper right", ncol=2)

print("Starting real-time plot... Ctrl+C to stop")

# Performance counters
packet_count = 0
plot_counter = 0
fps_timer = time.time()

try:
    while True:

        raw = ser.readline()

        if not raw:
            continue

        try:
            line = raw.decode("utf-8").strip()
        except UnicodeDecodeError:
            continue

        # Arduino sends a trailing comma
        # Example:
        # 0.1234,0.2345,...,0.9876,
        parts = [p for p in line.split(",") if p]

        if len(parts) != NUM_CHANNELS:
            continue

        try:
            values = [float(p) for p in parts]
        except ValueError:
            continue

        t = time.time() - start_time

        t_data.append(t)

        # DC removal
        for i in range(NUM_CHANNELS):
            dc_est[i] = (1 - alpha) * dc_est[i] + alpha * values[i]
            filtered = values[i] - dc_est[i]
            y_data[i].append(filtered)

        packet_count += 1
        plot_counter += 1

        # Print packet rate every second
        now = time.time()
        if now - fps_timer >= 1.0:
            # print(f"Packets/sec: {packet_count}")
            packet_count = 0
            fps_timer = now

        # Update plot less often
        if plot_counter >= PLOT_EVERY:
            plot_counter = 0

            for i, ln in enumerate(lines):
                ln.set_data(t_data, y_data[i])

            if len(t_data) > 1:
                ax.set_xlim(t_data[0], t_data[-1])

            fig.canvas.draw_idle()
            plt.pause(0.001)

except KeyboardInterrupt:
    print("\nStopping...")

finally:
    ser.close()
    plt.ioff()
    plt.show()