import math

import rclpy
from rclpy.node import Node
from rclpy.constants import S_TO_NS
from geometry_msgs.msg import Twist


class DShapeDrawer(Node):
    RADIUS = 2.0
    LINEAR_SPEED = 1.0
    TIMER_PERIOD = 0.01 # 100 Hz publish rate

    ANGULAR_SPEED = LINEAR_SPEED / RADIUS
    STRAIGHT_DURATION = (2.0 * RADIUS / LINEAR_SPEED)*S_TO_NS #in ns
    ARC_DURATION = (math.pi * RADIUS / LINEAR_SPEED)*S_TO_NS  #also in ns
    TURN_DURATION = ARC_DURATION / 2

    # State labels
    STATE_ARC = 0
    STATE_TURN = 1
    STATE_STRAIGHT = 2
    STATE_RESET = 3
    STATE_STOP = 4

    def __init__(self):
        super().__init__('D_shape_drawer')
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer = self.create_timer(self.TIMER_PERIOD, self.timer_callback)

        self.state = self.STATE_ARC
        self.start_time = self.get_clock().now()
        self.get_logger().info('Starting D-shape: arc segment')

    def publish_twist(self, linear_x: float, angular_z: float):
        msg = Twist()
        if type(linear_x) is not float:
            linear_x = float(linear_x)
        if type(angular_z) is not float:
            angular_z = float(angular_z)
        msg.linear.x = linear_x
        msg.angular.z = angular_z
        self.publisher.publish(msg)

    def timer_callback(self):
        elapsed = (self.get_clock().now() - self.start_time).nanoseconds

        match (self.state):
            case self.STATE_ARC:
                if elapsed < self.ARC_DURATION:
                    self.publish_twist(self.LINEAR_SPEED, self.ANGULAR_SPEED)
                else:
                    self.publish_twist(0, 0)
                    self.start_time = self.get_clock().now()
                    self.state = self.STATE_TURN
                    self.get_logger().info('Starting D-shape: aligning for straight segment')

            case self.STATE_TURN:
                if elapsed < self.TURN_DURATION:
                    self.publish_twist(0, self.ANGULAR_SPEED)
                else:
                    self.publish_twist(0, 0)
                    self.start_time = self.get_clock().now()
                    self.state = self.STATE_STRAIGHT
                    self.get_logger().info('Starting D-shape: straight segment')

            case self.STATE_STRAIGHT:
                if elapsed < self.STRAIGHT_DURATION:
                    self.publish_twist(self.LINEAR_SPEED, 0)
                else:
                    self.publish_twist(0, 0)
                    self.start_time = self.get_clock().now()
                    self.state = self.STATE_RESET
                    self.get_logger().info('Starting reset: heading')

            case self.STATE_RESET:
                if elapsed < self.TURN_DURATION:
                    self.publish_twist(0, self.ANGULAR_SPEED)
                else:
                    self.publish_twist(0, 0)
                    self.state = self.STATE_STOP
                    self.get_logger().info('D-shape complete — turtle back at start position and heading')
                    self.timer.cancel()

            case self.STATE_STOP:
                self.publish_twist(0, 0)
                self.timer.cancel()


def main(args=None):
    rclpy.init(args=args)
    node = DShapeDrawer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
