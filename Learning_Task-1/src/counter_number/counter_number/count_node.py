#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32

class Count(Node):
    def __init__(self):
        super().__init__('count_node')
        self.get_logger().info('Spinning up count_node')
        self.count_publisher = self.create_publisher(Int32, 'count', 10)
        self.count_tracker = dict()
        self.number_subscription = self.create_subscription(
            Int32,
            'number',
            self.number_callback,
            10
        )

    def number_callback(self, msg_in):
        self.get_logger().info(f'Received number {msg_in.data}')
        msg_out = Int32()
        msg_out.data = self.count_tracker[msg_in.data] = self.count_tracker.get(msg_in.data,0) + 1
        self.count_publisher.publish(msg_out)
        self.get_logger().info(f'Send count {msg_out.data}')

def main(args=None):
    rclpy.init(args=args)
    node = Count()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()