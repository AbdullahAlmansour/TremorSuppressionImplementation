#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import numpy as np
import matplotlib.pyplot as plt
import time
from std_msgs.msg import String
from interfaces.msg import ForceAngle

class GuiPlotter(Node):
    def __init__(self):
        super().__init__('gui_force_plotter')
        
        # 1. Setup the Figure and a Single Axes layout
        self.fig, self.ax = plt.subplots(1, 1, figsize=(10, 6))
        self.max_points = 100
        self.initial_time = self.get_clock().now().seconds_nanoseconds()
        self.initial_time = self.initial_time[0] + self.initial_time[1] * 1e-9

        self.phase_shift = 0.0  # Initialize phase shift for reference signal
        self.gate_prev = -1

        # Track initial angle calibration
        self.initial_angle = None
        self.toggle_count = 0  # Count how many times the gate has toggled to manage phase inversion
        
        # 2. Setup Plot Lines for Angle Only
        self.angle_line, = self.ax.plot([], [], label='Measured Angle (deg)', color='orange') 
        self.ref_line, = self.ax.plot([], [], label='Ref Angle (deg)', color='green', linestyle='--') 

        # Subplot Configurations
        self.ax.set_xlabel('Time (s)')
        self.ax.set_ylabel('Angle (degrees)')
        self.ax.set_title('Real-time Angle Measurement with Sinusoidal Reference')
        self.ax.legend(loc='upper right')

        self.fig.tight_layout()

        # Data buffers
        self.time_data = []
        self.angle_data = []
        self.ref_data = []      

        self.subscription = self.create_subscription(
            ForceAngle, 'force_angle_data', self.data_plotter, 10)
        
        # --- FORCE FULL SCREEN AT LAUNCH ---
        fig_manager = plt.get_current_fig_manager()
        try:
            fig_manager.full_screen_toggle() 
        except AttributeError:
            try:
                fig_manager.window.showMaximized()
            except AttributeError:
                pass

        plt.show(block=False)
        self.get_logger().info("Angle-Only GUI Plotter with Centered Reference initialized.")

    def data_plotter(self, msg):
        # Calculate and normalize time
        t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        t -= self.initial_time  
        
        # --- CALIBRATE INITIAL ANGLE ---
        if self.initial_angle is None:
            self.initial_angle = msg.angle
            self.get_logger().info(f"Initial angle calibrated baseline: {self.initial_angle:.2f} degrees")
        
        # --- GENERATE SINUSOIDAL REFERENCE SIGNAL FOR ANGLE ---
        freq = 0.75 
        amplitude = 25.0  # Fixed amplitude for consistent reference signal   
        signal_on_time = 10.0 # seconds

        gate = int(t / signal_on_time) % 2
        
        # Track when the gate changes
        if gate != self.gate_prev:
            self.gate_prev = gate
            # Only alternate phase when switching from OFF (0) to ON (1)
            if gate == 1:
                self.toggle_count += 1
                # If toggle_count is odd, shift phase by 180 degrees (pi) to invert the start direction
                if self.toggle_count % 2 == 1:
                    self.phase_shift = np.pi
                else:
                    self.phase_shift = 0.0

        # --- APPLY PHASE SHIFT IN THE SINE FUNCTION ---
        # Adding self.phase_shift inside the sine argument controls the starting direction
        ref_value = self.initial_angle + (amplitude * np.sin(2 * np.pi * freq * t + self.phase_shift)) 

        if gate == 0:
            ref_value = self.initial_angle  # Hold at baseline when OFF

        # Append data and manage circular buffer size
        self.time_data.append(t)
        if len(self.time_data) > self.max_points:
            self.time_data.pop(0)

        self.angle_data.append(msg.angle)
        self.ref_data.append(ref_value)
        
        if len(self.angle_data) > self.max_points:
            self.angle_data.pop(0)
        if len(self.ref_data) > self.max_points:
            self.ref_data.pop(0)

        # Update line trajectories
        self.angle_line.set_data(self.time_data, self.angle_data)
        self.ref_line.set_data(self.time_data, self.ref_data)

        # Rescale axes dynamically
        self.ax.relim()
        self.ax.autoscale_view()

        # Fix y-limit to 0 to 180 degrees for better visualization
        # self.ax.set_ylim(0, 180)
        # self.ax.set_xlim(min(self.time_data), max(self.time_data))

        # Flash updates to full screen canvas smoothly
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