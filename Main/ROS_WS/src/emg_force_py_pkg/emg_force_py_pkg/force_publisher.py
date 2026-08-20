#!/usr/bin/env python 3
import rclpy
from rclpy.node import Node
import os

import serial # pyserial library for serial communication
import struct

from interfaces.msg import ForceAngle
from std_msgs.msg import Header


class ForcePublisher(Node):
    def __init__(self):
        super().__init__('force_publisher')
        ## Serial communication parameters
        self.serial_port = '/dev/tty.usbserial-110'  # Replace with your ESP32 port
        self.baud_rate = 115200
        self.ser = serial.Serial(self.serial_port, self.baud_rate, timeout=1)
        # Packet structure: Little edian
        # Start (B: 1 byte),  timestamp (q: 8 bytes), 
        # force (f:4 bytes), angle (f:4 bytes)
        self.packet_format = '<Bqiff'
        self.packet_size = struct.calcsize(self.packet_format)

        # Publisher
        self.timer_period = 0.001  # seconds
        self.publisher = self.create_publisher(ForceAngle, 'force_angle_data', 10)
        self.timer = self.create_timer(self.timer_period, self.get_data)

    def get_data(self):
        if self.ser.read(1) == b'\xAA':  # Start byte
            remaining_bytes = self.ser.read(self.packet_size - 1)
            if len(remaining_bytes) == self.packet_size - 1:
                
                # Unpack the data according to the defined structure
                full_buffer = b'\xAA' + remaining_bytes                
                start, sec, usec, force, angle = struct.unpack(self.packet_format, full_buffer)
                # Topic message
                msg = ForceAngle()
                msg.header = Header()
                msg.header.frame_id = 'force_sensor'
                # Record timestamp
                msg.header.stamp.sec = sec
                msg.header.stamp.nanosec = usec * 1000  
                # Record force and angle
                msg.force = force
                msg.angle = angle
                # msg.arrival_time = self.get_clock().now().to_msg()
                # Publish the message
                self.publisher.publish(msg)

                # self.get_logger().info(f'Published Force: {force:.2f} N, Angle: {angle:.2f} degrees with timestamp: {msg.header.stamp.sec}.{msg.header.stamp.nanosec:09d}')

def main(args=None):
    rclpy.init(args=args)
    node = ForcePublisher()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()