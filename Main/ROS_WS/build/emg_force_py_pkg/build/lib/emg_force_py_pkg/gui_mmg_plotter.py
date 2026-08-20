#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import numpy as np
import matplotlib.pyplot as plt
import sys

from interfaces.msg import Mmg8ch

class GuiPlotter(Node):
    def __init__(self):
        super().__init__('gui_mmg_16ch_plotter')
        
        # 1. Setup a 4x4 Grid for 16 channels total
        self.fig, self.ax = plt.subplots(4, 4, figsize=(14, 9))
        self.max_points = 250
        self.initial_time = None
        
        self.cmap = plt.get_cmap('tab10')
        self.lines = []
        
        # 2. Build 16 subplots: Rows 0-1 for Top Sensor, Rows 2-3 for Bottom Sensor
        for i in range(16):
            row, col = i // 4, i % 4
            sensor_group = "Top" if i < 8 else "Bottom"
            ch_num = (i % 8) + 1
            
            line, = self.ax[row, col].plot([], [], label=f'{sensor_group} Ch {ch_num}', color=self.cmap(i % 10))
            self.ax[row, col].set_xlabel('Time (s)', fontsize=8)
            self.ax[row, col].set_ylabel('MMG', fontsize=8)  
            self.ax[row, col].set_title(f'{sensor_group} Ch {ch_num}', fontsize=9)
            self.lines.append(line)

        self.fig.tight_layout()
        
        # 3. Independent NumPy Pre-allocated Buffers
        self.time_top = np.zeros(self.max_points)
        self.mmg_top = np.zeros((8, self.max_points))
        self.counter_top = 0

        self.time_bottom = np.zeros(self.max_points)
        self.mmg_bottom = np.zeros((8, self.max_points))
        self.counter_bottom = 0

        # 4. Separate ROS 2 Subscribers
        self.sub_top = self.create_subscription(
            Mmg8ch, 'mmg_data_top', self.callback_top, 10)
            
        self.sub_bottom = self.create_subscription(
            Mmg8ch, 'mmg_data_bottom', self.callback_bottom, 10)

        # 5. Decoupled 30 FPS UI Update loop
        self.gui_timer = self.create_timer(0.033, self.update_plot)

        # --- NON-BLOCKING COMFORTABLE WINDOW STATE ---
        fig_manager = plt.get_current_fig_manager()
        try:
            fig_manager.window.showMaximized()
        except AttributeError:
            pass

        # Display and flush immediate graphics context to OS window server
        plt.show(block=False)
        plt.pause(0.1)  # Crucial on macOS to force the window server to draw the frame
        
        self.get_logger().info("16-Channel MMG GUI Plotter successfully active.")

    def get_normalized_time(self, msg):
        t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.initial_time is None:
            self.initial_time = t
        return t - self.initial_time

    def callback_top(self, msg):
        t_norm = self.get_normalized_time(msg)
        if self.counter_top < self.max_points:
            self.time_top[self.counter_top] = t_norm
            for i in range(8):
                self.mmg_top[i, self.counter_top] = msg.mmg_channels[i]
            self.counter_top += 1
        else:
            self.time_top = np.roll(self.time_top, -1)
            self.time_top[-1] = t_norm
            for i in range(8):
                self.mmg_top[i] = np.roll(self.mmg_top[i], -1)
                self.mmg_top[i, -1] = msg.mmg_channels[i]

    def callback_bottom(self, msg):
        t_norm = self.get_normalized_time(msg)
        if self.counter_bottom < self.max_points:
            self.time_bottom[self.counter_bottom] = t_norm
            for i in range(8):
                self.mmg_bottom[i, self.counter_bottom] = msg.mmg_channels[i]
            self.counter_bottom += 1
        else:
            self.time_bottom = np.roll(self.time_bottom, -1)
            self.time_bottom[-1] = t_norm
            for i in range(8):
                self.mmg_bottom[i] = np.roll(self.mmg_bottom[i], -1)
                self.mmg_bottom[i, -1] = msg.mmg_channels[i]

    def update_plot(self):
        # Render TOP sensor channels (0-7)
        if self.counter_top > 0:
            v_len_top = min(self.counter_top, self.max_points)
            t_slice_top = self.time_top[:v_len_top]
            t_min_t, t_max_t = t_slice_top[0], t_slice_top[-1]
            
            for i in range(8):
                d_slice = self.mmg_top[i, :v_len_top]
                self.lines[i].set_data(t_slice_top, d_slice)
                
                d_min, d_max = np.min(d_slice), np.max(d_slice)
                padding = max((d_max - d_min) * 0.1, 10.0)
                
                row, col = i // 4, i % 4
                self.ax[row, col].set_ylim(d_min - padding, d_max + padding)
                if t_max_t > t_min_t:
                    self.ax[row, col].set_xlim(t_min_t, t_max_t)

        # Render BOTTOM sensor channels (8-15)
        if self.counter_bottom > 0:
            v_len_bot = min(self.counter_bottom, self.max_points)
            t_slice_bot = self.time_bottom[:v_len_bot]
            t_min_b, t_max_b = t_slice_bot[0], t_slice_bot[-1]
            
            for i in range(8):
                idx = i + 8  
                d_slice = self.mmg_bottom[i, :v_len_bot]
                self.lines[idx].set_data(t_slice_bot, d_slice)
                
                d_min, d_max = np.min(d_slice), np.max(d_slice)
                padding = max((d_max - d_min) * 0.1, 10.0)
                
                row, col = idx // 4, idx % 4
                self.ax[row, col].set_ylim(d_min - padding, d_max + padding)
                if t_max_b > t_min_b:
                    self.ax[row, col].set_xlim(t_min_b, t_max_b)

        # Refresh canvas 
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()


def main(args=None):
    rclpy.init(args=args)
    gui_plotter = GuiPlotter()
    
    # --- HYBRID CO-PROCESSING LOOP ---
    # Spin ROS messages and tick Matplotlib's UI scheduler side-by-side
    try:
        while rclpy.ok():
            rclpy.spin_once(gui_plotter, timeout_sec=0.001)
            plt.pause(0.0001)  
    except KeyboardInterrupt:
        pass
    finally:
        gui_plotter.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()