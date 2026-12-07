import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray


class EMSPublisher(Node):

    def __init__(self):
        super().__init__('ems_publisher')

        self.publisher = self.create_publisher(
            UInt8MultiArray,
            'ems_channels',
            10
        ) # Type: UInt8MultiArray, Topic: ems_channels, Queue Size: 10

        # 40 ms (25 Hz) avoids saturating the ESP32 UDP XRCE-DDS buffer
        self.publish_period = 0.04 # seconds
        self.timer = self.create_timer(
            self.publish_period,
            self.publish_signal
        ) # Period: 0.04 seconds (25 Hz), Callback: publish_signal

        self.t = 0.0
        self.t_prev = self.t

        self.switching_frequency = 2.0 # Hz
        self.switching_period = 1.0 / self.switching_frequency # seconds
        self.relay_state = 0 # 0: OFF, 1: ON

    def publish_signal(self):
        msg = UInt8MultiArray()
        if self.t - self.t_prev >= self.switching_period:
            self.relay_state = 1 - self.relay_state # Toggle relay state
            self.t_prev = self.t

        # Shift [-127, +127] into unsigned [1, 254] centered at 127 (~1.65 V)
        ch0 = int(127.5 + 126.5 * math.sin(2.0 * math.pi * self.t))
        ch1 = int(127.5 + 126.5 * math.cos(2.0 * math.pi * self.t))

        # msg.data = [
        #     self.relay_state*max(1, min(254, ch0)),
        #     self.relay_state*max(1, min(254, ch1))
        # ]
        msg.data = [
                    max(1, min(254, ch0)),
                    max(1, min(254, ch1))
                ]

        self.publisher.publish(msg)
        self.t += self.publish_period


def main(args=None):
    rclpy.init(args=args)
    node = EMSPublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()