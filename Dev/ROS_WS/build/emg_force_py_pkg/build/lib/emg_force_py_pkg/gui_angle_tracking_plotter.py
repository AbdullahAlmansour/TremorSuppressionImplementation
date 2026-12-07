#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import numpy as np
import matplotlib.pyplot as plt
from interfaces.msg import ForceAngle

class GuiPlotter(Node):
    def __init__(self):
        super().__init__('gui_angle_tracking_plotter',
                         automatically_declare_parameters_from_overrides=True)

        # Sinusoidal Reference configurations
        self.Freq_chirp_on = self.get_parameter('Freq_chirp_on').value
        self.Freq_min = self.get_parameter('Freq_min').value 
        self.Freq_max = self.get_parameter('Freq_max').value
        self.Freq_steps = self.get_parameter('Freq_steps').value
        self.Freq_range = self.Freq_max - self.Freq_min
        self.Freq_increment = self.Freq_range / (self.Freq_steps - 1) if self.Freq_steps > 1 else 0.0
        
        self.Amplitude_chirp_on = self.get_parameter('Amplitude_chirp_on').value 
        self.Amplitude_min = self.get_parameter('Amplitude_min').value 
        self.Amplitude_max = self.get_parameter('Amplitude_max').value
        self.Amplitude_steps = self.get_parameter('Amplitude_steps').value
        self.Amplitude_range = self.Amplitude_max - self.Amplitude_min
        self.Amplitude_increment = self.Amplitude_range / (self.Amplitude_steps - 1) if self.Amplitude_steps > 1 else 0.0
        
        # Operational parameters
        self.chirp_increment_period = 4.0
        self.A = self.Amplitude_min
        self.f = self.Freq_min
        self.prev_t = 0.0
        self.phase = 0.0
        
        # Calibration state variables
        self.mid_angle = 90.0 
        self.Angle_max_flexion = self.mid_angle
        self.Angle_max_extension = self.mid_angle

        # Data arrays
        self.time_data = []
        self.angle_data = []
        self.traj_data = []
        
        # Timeline trackers
        self.initial_time = None
        self.initalisation_period = 10.0 
        self.inc_time = self.initalisation_period  # RESET: Sync increment tracking to end of calibration
        self.increasing_amp = True
        self.increasing_freq = True

        # Setup Figure for live plotting
        self.fig, self.ax = plt.subplots(figsize=(12, 6))
        self.ax.set_xlabel('Time (s)')
        self.ax.set_ylabel('Angle (degrees)')
        self.ax.set_title('Real-time Angle Tracking Reference')
        self.angle_line, = self.ax.plot([], [], label='Measured Angle', color='orange')
        self.traj_line, = self.ax.plot([], [], label='Target Trajectory', color='black')
        self.ax.legend(loc='upper right')
        self.ax.set_ylim(0, 180)
        self.max_points = 250  # Expanded points window for better rolling trace history

        # Decouple the heavy UI rendering task to run at 30 FPS (~33ms loop)
        self.gui_timer = self.create_timer(0.033, self.update_plot)
        
        manager = plt.get_current_fig_manager()
        manager.full_screen_toggle()
        plt.show(block=False)

        self.subscription = self.create_subscription(
            ForceAngle, 'force_angle_data', self.data_callback, 10)

    def data_callback(self, msg):
        t_raw = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.initial_time is None:
            self.initial_time = t_raw
            self.prev_t = 0.0
            return

        t = t_raw - self.initial_time
        dt = t - self.prev_t
        self.prev_t = t

        # Core Phase Progression tracker
        self.phase += 2 * np.pi * self.f * dt

        # ===== PHASE 1: INITIALISATION & CALIBRATION (0s to 10s) =====
        if t <= self.initalisation_period:
            if msg.angle > self.Angle_max_flexion:
                self.Angle_max_flexion = msg.angle
            if msg.angle < self.Angle_max_extension:
                self.Angle_max_extension = msg.angle

            max_flexion = abs(self.Angle_max_flexion - self.mid_angle)
            max_extension = abs(self.Angle_max_extension - self.mid_angle)

            # Re-scale parameters dynamically based on biological ROM limits achieved
            self.Amplitude_max = max(min(max_flexion, max_extension), self.Amplitude_min + 5.0)
            self.Amplitude_range = self.Amplitude_max - self.Amplitude_min
            self.Amplitude_increment = self.Amplitude_range / (self.Amplitude_steps - 1)
            
            traj_angle = self.mid_angle

        # ===== PHASE 2: EXPERIMENTAL TRIAL CHIRPING RUNS (> 10s) =====
        else:
            # 1. INDEPENDENT AMPLITUDE UPDATE ENGINE
            if self.Amplitude_chirp_on:
                if (t - self.inc_time) > self.chirp_increment_period:
                    self.A += self.Amplitude_increment
                    
                    # Boundary protection check
                    tol = 1e-2
                    if self.increasing_amp and (self.A >= self.Amplitude_max - tol):
                        self.A = self.Amplitude_max
                        self.increasing_amp = False
                        self.Amplitude_increment = -self.Amplitude_increment
                    elif not self.increasing_amp and (self.A <= self.Amplitude_min + tol):
                        self.A = self.Amplitude_min
                        self.increasing_amp = True
                        self.Amplitude_increment = abs(self.Amplitude_increment)

            # 2. INDEPENDENT FREQUENCY UPDATE ENGINE (FIXED: Swapped 'elif' to 'if')
            if self.Freq_chirp_on:
                if (t - self.inc_time) > self.chirp_increment_period:
                    self.f += self.Freq_increment
                    
                    # Boundary protection check
                    tol = 1e-3
                    if self.increasing_freq and (self.f >= self.Freq_max - tol):
                        self.f = self.Freq_max
                        self.increasing_freq = False
                        self.Freq_increment = -self.Freq_increment
                    elif not self.increasing_freq and (self.f <= self.Freq_min + tol):
                        self.f = self.Freq_min
                        self.increasing_freq = True
                        self.Freq_increment = abs(self.Freq_increment)

            # Shift tracking step base anchor point once window constraint updates
            if (t - self.inc_time) > self.chirp_increment_period:
                self.inc_time = t

            traj_angle = self.A * np.sin(self.phase) + self.mid_angle

        # Thread safe memory logging
        self.time_data.append(t)
        self.angle_data.append(msg.angle)
        self.traj_data.append(traj_angle)
        
        if len(self.time_data) > self.max_points:
            self.time_data.pop(0)
            self.angle_data.pop(0)
            self.traj_data.pop(0)

    def update_plot(self):
        if not self.time_data:
            return
        
        # Render update sets asynchronously
        self.angle_line.set_data(self.time_data, self.angle_data)  
        self.traj_line.set_data(self.time_data, self.traj_data)

        self.ax.set_xlim(self.time_data[0], self.time_data[-1])
        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()

def main(args=None):
    rclpy.init(args=args)
    gui_plotter = GuiPlotter()
    
    try:
        while rclpy.ok():
            rclpy.spin_once(gui_plotter, timeout_sec=0.001)
            plt.pause(0.0001)  # Gives the macOS window manager time to draw lines
    except KeyboardInterrupt:
        pass
    finally:
        gui_plotter.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()