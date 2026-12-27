import math

import rclpy
from geometry_msgs.msg import TwistStamped
from mavros_msgs.msg import State
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformException, TransformListener


TIMEOUT = 0.5   # seconds


class VelocityBridge(Node):
    def __init__(self):
        super().__init__('velocity_bridge')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.active = False # True when armed and in GUIDED mode
        self.create_subscription(State, '/mavros/state', self.on_state, 10)

        self.vel_cmd = TwistStamped()
        self.vel_cmd_time = self.get_clock().now()
        self.create_subscription(TwistStamped, '/cmd_vel_safe', self.on_vel_cmd, 10)
        self.vel_publisher = self.create_publisher(TwistStamped, '/mavros/setpoint_velocity/cmd_vel', 10)
        self.create_timer(1.0 / 20.0, self.on_timer)    # 20 Hz

    def on_state(self, msg):
        if msg.armed and msg.mode == 'GUIDED':
            self.active = True
        else:
            self.active = False

    def on_vel_cmd(self, msg):
        self.vel_cmd = msg
        self.vel_cmd_time = self.get_clock().now()

    def get_yaw(self):
        try:
            t = self.tf_buffer.lookup_transform('map', 'base_link', Time())
        except TransformException:
            return None # position unknown

        q = t.transform.rotation
        return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y**2 + q.z**2))

    def on_timer(self):
        if not self.active:
            return

        out = TwistStamped()    # default: 0s -> hover
        out.header.stamp = self.get_clock().now().to_msg()
        out.header.frame_id = 'map'

        age = (self.get_clock().now() - self.vel_cmd_time).nanoseconds / 1e9

        yaw = self.get_yaw()
        if age < TIMEOUT and yaw is not None:
            vx = self.vel_cmd.twist.linear.x
            vy = self.vel_cmd.twist.linear.y
            out.twist.linear.x = vx * math.cos(yaw) - vy * math.sin(yaw)
            out.twist.linear.y = vx * math.sin(yaw) + vy * math.cos(yaw)

        self.vel_publisher.publish(out)


def main():
    rclpy.init()
    node = VelocityBridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()