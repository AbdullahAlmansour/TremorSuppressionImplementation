#!/usr/bin/env python3

import sys
import threading

import numpy as np
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Int32MultiArray, Float32MultiArray

import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets


# ============================================================
# CONFIGURATION
# ============================================================

TOPIC_NAME = '/mmg_top8ch_data'

MSG_TYPE = Int32MultiArray
# Change to Float32MultiArray if required.

NUM_CHANNELS = 8

WINDOW_SAMPLES = 1000

REFRESH_HZ = 50

# Optional fixed Y-axis limits.
# Set to None to retain automatic Y-axis scaling.
Y_RANGE = None
# Example: Y_RANGE = (-5000, 5000)


# ============================================================
# PYQTGRAPH CONFIGURATION
# ============================================================

pg.setConfigOptions(
    antialias=False,
    foreground='k',
    background='w'
)


# ============================================================
# ROS2 SUBSCRIBER WITH CIRCULAR BUFFER
# ============================================================

class MMGSubscriber(Node):

    def __init__(self, num_channels, window_samples):

        super().__init__('mmg_live_plotter')

        self.num_channels = num_channels
        self.window_samples = window_samples

        # Circular buffer
        self.buffer = np.zeros(
            (num_channels, window_samples),
            dtype=np.float64
        )

        self.write_index = 0
        self.samples_received = 0

        self.lock = threading.Lock()

        self.subscription = self.create_subscription(
            MSG_TYPE,
            TOPIC_NAME,
            self.listener_callback,
            qos_profile_sensor_data
        )

        self.get_logger().info(
            f'Subscribed to {TOPIC_NAME} '
            f'({MSG_TYPE.__name__})'
        )

    def listener_callback(self, msg):

        if len(msg.data) < self.num_channels:
            return

        # Insert new sample without shifting the buffer.
        with self.lock:

            self.buffer[:, self.write_index] = (
                msg.data[:self.num_channels]
            )

            self.write_index += 1

            if self.write_index >= self.window_samples:
                self.write_index = 0

            if self.samples_received < self.window_samples:
                self.samples_received += 1

    def get_ordered_data(self, output):

        """
        Copies circular buffer into chronological order.

        The output array is reused to avoid unnecessary
        memory allocations during plotting.
        """

        with self.lock:

            n = self.samples_received
            idx = self.write_index
            size = self.window_samples

            if n < size:

                # Right-align available samples.
                output.fill(0)

                output[:, size-n:] = self.buffer[:, :n]

            else:

                # Buffer is full.
                # Oldest sample is at write_index.

                first_length = size - idx

                output[:, :first_length] = (
                    self.buffer[:, idx:]
                )

                if idx > 0:

                    output[:, first_length:] = (
                        self.buffer[:, :idx]
                    )


# ============================================================
# LIVE PLOT WINDOW
# ============================================================

class LivePlotWindow(QtWidgets.QMainWindow):

    def __init__(self, ros_node):

        super().__init__()

        self.ros_node = ros_node

        self.setWindowTitle(
            'Live 8-Channel MMG Stream'
        )

        self.resize(1100, 800)

        # ----------------------------------------------------
        # Graphics layout
        # ----------------------------------------------------

        self.graphics_widget = pg.GraphicsLayoutWidget()

        self.setCentralWidget(self.graphics_widget)

        self.curves = []
        self.plots = []

        colors = [
            '#1f77b4',
            '#ff7f0e',
            '#2ca02c',
            '#d62728',
            '#9467bd',
            '#8c564b',
            '#e377c2',
            '#17becf'
        ]

        # Reusable plotting arrays
        self.x_data = np.arange(
            WINDOW_SAMPLES,
            dtype=np.float64
        )

        self.plot_buffer = np.zeros(
            (NUM_CHANNELS, WINDOW_SAMPLES),
            dtype=np.float64
        )

        # ----------------------------------------------------
        # Create channel plots
        # ----------------------------------------------------

        for ch in range(NUM_CHANNELS):

            plot = self.graphics_widget.addPlot(
                row=ch,
                col=0
            )

            plot.setLabel('left', f'Ch {ch}')

            plot.showGrid(
                x=True,
                y=True,
                alpha=0.3
            )

            # Disable horizontal auto-ranging.
            plot.enableAutoRange(
                axis=pg.ViewBox.XAxis,
                enable=False
            )

            plot.setXRange(
                0,
                WINDOW_SAMPLES - 1,
                padding=0
            )

            # Optional fixed vertical range.
            if Y_RANGE is not None:

                plot.setYRange(
                    Y_RANGE[0],
                    Y_RANGE[1],
                    padding=0
                )

            else:

                plot.enableAutoRange(
                    axis=pg.ViewBox.YAxis,
                    enable=True
                )

            # Hide intermediate X axes.
            if ch < NUM_CHANNELS - 1:

                plot.hideAxis('bottom')

            else:

                plot.setLabel('bottom', 'Samples')

            # Create curve.
            curve = plot.plot(
                pen=pg.mkPen(
                    color=colors[ch],
                    width=1.5
                )
            )

            # Optimise rendering.
            curve.setClipToView(True)

            curve.setDownsampling(
                auto=True,
                method='peak'
            )

            self.curves.append(curve)
            self.plots.append(plot)

        # ----------------------------------------------------
        # GUI update timer
        # ----------------------------------------------------

        self.timer = QtCore.QTimer(self)

        self.timer.timeout.connect(
            self.update_plots
        )

        self.timer.start(
            max(1, round(1000 / REFRESH_HZ))
        )

    # --------------------------------------------------------
    # Update all plots
    # --------------------------------------------------------

    def update_plots(self):

        # Get chronological data.
        # Reuses preallocated memory.

        self.ros_node.get_ordered_data(
            self.plot_buffer
        )

        # Update curves.
        for ch in range(NUM_CHANNELS):

            self.curves[ch].setData(
                self.x_data,
                self.plot_buffer[ch]
            )

    # --------------------------------------------------------
    # Clean shutdown
    # --------------------------------------------------------

    def closeEvent(self, event):

        self.timer.stop()

        event.accept()


# ============================================================
# MAIN
# ============================================================

def main():

    rclpy.init()

    node = MMGSubscriber(
        NUM_CHANNELS,
        WINDOW_SAMPLES
    )

    # ROS2 runs independently of the GUI thread.
    ros_thread = threading.Thread(
        target=rclpy.spin,
        args=(node,),
        daemon=True
    )

    ros_thread.start()

    app = QtWidgets.QApplication(sys.argv)

    window = LivePlotWindow(node)

    window.show()

    try:

        exit_code = app.exec()

    finally:

        node.destroy_node()

        rclpy.shutdown()

        ros_thread.join(timeout=2.0)

    sys.exit(exit_code)


if __name__ == '__main__':

    main()