#!/usr/bin/env python3
import os
import time
import socket
import struct
import rclpy
from rclpy.node import Node
from std_msgs.msg import Header
from interfaces.msg import Mmg8ch


class MMGPublisher(Node):
    def __init__(self):
        super().__init__('mmg_publisher')

        # 1. Declare and grab the custom UDP port from the launch parameters
        self.declare_parameter('UDP_PORT', 12345)
        self.UDP_IP = "0.0.0.0"
        self.UDP_PORT = self.get_parameter('UDP_PORT').get_parameter_value().integer_value
        
        # 2. Define packet blueprint dimensions
        self.PACKET_FORMAT = "=BB8HB"  # 2 start bytes [BB] + 8x 16-bit integers [8H] + 1 byte checksum [B]
        self.PACKET_SIZE = struct.calcsize(self.PACKET_FORMAT)
        self.BUFFER_SIZE = 1024

        # 3. Initialize and bind the network interface socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((self.UDP_IP, self.UDP_PORT))
        
        # CRITICAL: Prevent socket blocking from starving the single-threaded executor
        self.sock.setblocking(False)
        
        # 4. Set up the high-frequency publication structures
        self.publisher = self.create_publisher(Mmg8ch, 'mmg_data', 10)
        
        self.get_logger().info(
            f"[{self.get_name()}] Node initialized. Listening on port {self.UDP_PORT} -> "
            f"Publishing to topic: {self.publisher.topic_name}"
        )

        # 5. Kick off high-frequency data sampling timer loops (1000Hz)
        self.timer_period = 0.001  
        self.timer = self.create_timer(self.timer_period, self.get_data)

    def get_data(self):
        try:
            # Non-blocking fetch: retrieves data immediately if available, else raises BlockingIOError
            data, addr = self.sock.recvfrom(self.BUFFER_SIZE)
        except (BlockingIOError, socket.error):
            # No data available in the network buffer during this 1ms slice; skip safely
            return

        # Verify packet size
        if len(data) == self.PACKET_SIZE:
            # Unpack the packet according to the defined structure
            unpacked = struct.unpack(self.PACKET_FORMAT, data)

            # Packet headers
            start_1, start_2 = unpacked[0], unpacked[1]
            # Sensor data (8 channels)
            sensor_data = list(unpacked[2:10])
            # Checksum byte
            received_checksum = unpacked[10]

            # Validate Header Markers using hexadecimal directly
            if start_1 == 0xAA and start_2 == 0xBB:
                # Validate checksum using XOR logic matching your embedded firmware
                calc_checksum = 0
                for val in sensor_data:
                    calc_checksum ^= (val & 0xFF)
                    calc_checksum ^= ((val >> 8) & 0xFF)

                if calc_checksum == received_checksum:
                    # Construct and populate your custom message type
                    msg = Mmg8ch()
                    msg.header = Header()
                    msg.header.stamp = self.get_clock().now().to_msg() # Inject precise ROS 2 time
                    msg.header.frame_id = 'mmg_arm_strap'
                    
                    # Safely copy values to the message array
                    for i in range(8):
                        msg.mmg_channels[i] = sensor_data[i]
                        
                    self.publisher.publish(msg)
                else:
                    self.get_logger().warning("Data corrupted: Checksum mismatch", throttle_duration_sec=1.0)
            else:
                self.get_logger().warning("Misaligned packet: Invalid start markers", throttle_duration_sec=1.0)
        else:
            self.get_logger().warning(f"Unexpected packet size received: {len(data)} bytes", throttle_duration_sec=1.0)


def main(args=None):
    rclpy.init(args=args)
    try:
        node = MMGPublisher()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Cleanly shut down network assets and ROS context
        rclpy.shutdown()


if __name__ == '__main__':
    main()