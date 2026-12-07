#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from mindrove.board_shim import BoardShim, MindRoveInputParams, BoardIds
from mindrove.data_filter import DataFilter, FilterTypes, WindowOperations, DetrendOperations
from interfaces.msg import Emg8ch
from std_msgs.msg import Header
from builtin_interfaces.msg import Time

class EMGPublisher(Node):
    def __init__(self, board_shim):
        super().__init__('emg_publisher')
        self.board_id = board_shim.get_board_id()
        self.board_shim = board_shim
        self.emg_channels = BoardShim.get_emg_channels(self.board_id)
        self.timestamp_channel = BoardShim.get_timestamp_channel(self.board_id)
        self.sampling_rate = BoardShim.get_sampling_rate(self.board_id)
        self.window_size = 1
        self.num_points = self.window_size * self.sampling_rate
        
        # Publisher
        self.timer_period = 0.001  # seconds
        self.emg_publisher = self.create_publisher(Emg8ch, 'emg_data', 10) 
        self.raw_publisher = self.create_publisher(Emg8ch, 'raw_emg_data', 10)
        
        self.timer = self.create_timer(self.timer_period, self.get_data)


    def get_data(self):
        data = self.board_shim.get_current_board_data(self.num_points)
        if data.size > 0:
            # time_of_arrival = self.get_clock().now().to_msg()
            # Filtered EMG message
            emg = Emg8ch()
            emg.header = Header()
            emg.header.frame_id = 'emg_arm_strap'
            # Raw EMG message
            raw = Emg8ch()
            raw.header = Header()
            raw.header.frame_id = 'emg_arm_strap'

            # Record timestamp
            timestamp = data[self.timestamp_channel][-1]
            # emg.arrival_time = time_of_arrival
            seconds = int(timestamp)
            nanoseconds = int((timestamp - seconds) * 1e9)
            emg.header.stamp.sec = seconds
            emg.header.stamp.nanosec = nanoseconds
            raw.header.stamp.sec = seconds
            raw.header.stamp.nanosec = nanoseconds    
            # raw.arrival_time = time_of_arrival

            # Read EMG Channels 
            for count, channel in enumerate(self.emg_channels):
                # Record raw EMG data
                raw.emg_channels[count] = data[channel][-1]
                # Filter EMG data
                DataFilter.detrend(data[channel], DetrendOperations.CONSTANT.value) # Remove DC offset
                # DataFilter.perform_lowpass(data[channel], self.sampling_rate, 250.0, 2, 
                #                         FilterTypes.BUTTERWORTH.value, 0)
                # DataFilter.perform_highpass(data[channel], self.sampling_rate, 0.1, 2, 
                #                         FilterTypes.BUTTERWORTH.value, 0)
                # Record filtered EMG data
                emg.emg_channels[count] = data[channel][-1]

            # Publish data
            self.emg_publisher.publish(emg)
            self.raw_publisher.publish(raw)
            
            # Log mesurement
            self.get_logger().info(f'Published EMG data with timestamp: {emg.header.stamp.sec}.{emg.header.stamp.nanosec:09d}')

            

def main(args=None):
    rclpy.init(args=args)
    params = MindRoveInputParams()
    board_shim = BoardShim(BoardIds.MINDROVE_WIFI_BOARD, params)
    board_shim.prepare_session()
    board_shim.start_stream()
    node = EMGPublisher(board_shim)
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()