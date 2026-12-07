import rclpy
from rclpy.node import Node
import numpy as np
import matplotlib.pyplot as plt

from std_msgs.msg import String
from interfaces.msg import Emg8ch

class GuiPlotter(Node):
    def __init__(self):
        super().__init__('gui_plotter')
        
        # 1. Setup the Figure and Axes once
        self.fig, self.ax = plt.subplots(2,4, figsize=(12, 6))
        self.max_points = 250
        self.sliding_window_sec = 10 # seconds of data to show at once
        self.initial_time = self.get_clock().now().seconds_nanoseconds()
        self.initial_time = self.initial_time[0] + self.initial_time[1] * 1e-9
        
        # 2. Initialize 8 line objects with empty data
        self.cmap = plt.get_cmap('tab10')  # Get a colormap with enough distinct colors
        self.lines = []
        for i in range(8):
            row, col = i // 4, i % 4
            line, = self.ax[row, col].plot([], [], label=f'EMG Channel {i+1}', color=self.cmap(i))
            self.ax[row, col].set_xlabel('Time (s)')
            self.ax[row, col].set_ylabel('EMG Signal')  
            self.ax[row, col].set_title(f'EMG Channel {i+1}')
            self.ax[row, col].set_ylim(-10000, 10000)  # Set y-limits for EMG signals
            self.lines.append(line)

        self.fig.tight_layout()
        
        # Data buffers
        self.time_data = []
        self.emg_data = [[] for _ in range(8)]

        self.subscription = self.create_subscription(
            Emg8ch, 'emg_data', self.data_plotter, 10)

        # Show the plot in non-blocking mode
        plt.show(block=False)

    def data_plotter(self, msg):
        # Calculate time
        t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        t -= self.initial_time  # Normalize time to start from zero
        
        # Append and manage buffer size
        self.time_data.append(t)
        if len(self.time_data) > self.max_points:
            self.time_data.pop(0)

        for i in range(8):
            self.emg_data[i].append(msg.emg_channels[i])
            if len(self.emg_data[i]) > self.max_points:
                self.emg_data[i].pop(0)
            
            # 3. UPDATE existing line data (Very fast)
            self.lines[i].set_data(self.time_data, self.emg_data[i])
            self.ax[i//4, i%4].set_ylim(min(self.emg_data[i])*1.1, max(self.emg_data[i])*1.1)
            self.ax[i//4, i%4].set_xlim(min(self.time_data), max(self.time_data))
        
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()

def main(args=None):
    rclpy.init(args=args)
    gui_plotter = GuiPlotter()
    rclpy.spin(gui_plotter)
    gui_plotter.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()