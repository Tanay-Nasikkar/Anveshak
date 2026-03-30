#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
import time

class Number(Node):
    def __init__(self):
        super().__init__('number_node')
        self.get_logger().info('Spinning up number_node')
        self.number_publisher = self.create_publisher(Int32, 'number', 10)
        self.count_subscription = self.create_subscription(
            Int32,
            'count',
            self.count_callback,
            10
        )
        self.n = 0
        if self.number_publisher.get_subscription_count() < 1:
            self.get_logger().info("Waiting for at least 1 subscriber to 'number' topic")
        self.timer = self.create_timer(0.5, self.send_initial_msg,)

    def send_initial_msg(self):
        if self.number_publisher.get_subscription_count() < 1:
            return
        self.number_publisher.publish(Int32(data=self.n))
        self.get_logger().info(f"Sent number {self.n}")
        self.timer.destroy()

    def count_callback(self, msg_in):
        self.get_logger().info(f'Received count {msg_in.data}')
        if msg_in.data>=self.n:
            self.n += 1
        
        # Sleep for demo purposes
        # time.sleep(0.5)
        
        self.number_publisher.publish(Int32(data=self.n))
        self.get_logger().info(f'Sent number {self.n}')

def main(args=None):
    rclpy.init(args=args)
    node = Number()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()