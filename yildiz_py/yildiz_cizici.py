import math
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


class YildizCizici(Node):
    def __init__(self):
        super().__init__('yildiz_cizici')

        # Kenar uzunluğu parametresi (varsayılan: 4.0)
        self.declare_parameter('kenar', 4.0)
        self.kenar = float(self.get_parameter('kenar').value)

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.pose = None
        self.get_logger().info(f'YildizCizici baslatildi (kenar={self.kenar}). Pose bekleniyor...')

    def pose_callback(self, msg: Pose):
        self.pose = msg

    def wait_for_pose(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.05)

    @staticmethod
    def normalize_angle(angle: float) -> float:
        while angle > math.pi:
            angle -= 2.0 * math.pi
        while angle < -math.pi:
            angle += 2.0 * math.pi
        return angle

    def stop_turtle(self):
        self.cmd_pub.publish(Twist())
        rclpy.spin_once(self, timeout_sec=0.02)

    def go_to_goal(self, target_x: float, target_y: float, target_theta: float = 0.0):
        """Kaplumbagayi (target_x, target_y) noktasina goturur ve target_theta acisina hizalar."""
        self.wait_for_pose()
        self.get_logger().info(f'Baslangic noktasina gidiliyor: ({target_x}, {target_y}), yon: {math.degrees(target_theta):.1f} deg')

        # 1. Asama: Hedef (x, y) koordinatina ilerle
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            dx = target_x - self.pose.x
            dy = target_y - self.pose.y
            distance = math.hypot(dx, dy)

            if distance < 0.02:
                break

            desired_angle = math.atan2(dy, dx)
            angle_error = self.normalize_angle(desired_angle - self.pose.theta)

            cmd = Twist()
            if abs(angle_error) > 0.15:
                cmd.angular.z = 2.5 * angle_error
            else:
                cmd.linear.x = min(2.0 * distance, 2.0)
                cmd.angular.z = 3.0 * angle_error

            self.cmd_pub.publish(cmd)

        self.stop_turtle()

        # 2. Asama: Hedef yonelim acisina (0 radyan) don
        self.rotate_to_angle(target_theta)
        self.get_logger().info(
            f'Konumlandirma tamamlandi: x={self.pose.x:.2f}, y={self.pose.y:.2f}, theta={math.degrees(self.pose.theta):.2f} deg'
        )

    def rotate_to_angle(self, target_theta: float):
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            error = self.normalize_angle(target_theta - self.pose.theta)
            if abs(error) < 0.005:
                break
            cmd = Twist()
            cmd.angular.z = max(min(2.5 * error, 2.0), -2.0)
            if abs(cmd.angular.z) < 0.15:
                cmd.angular.z = 0.15 if error > 0 else -0.15
            self.cmd_pub.publish(cmd)
        self.stop_turtle()

    def move_forward(self, distance: float):
        self.wait_for_pose()
        start_x = self.pose.x
        start_y = self.pose.y

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.02)
            traveled = math.hypot(self.pose.x - start_x, self.pose.y - start_y)
            remaining = distance - traveled
            if remaining <= 0.01:
                break
            cmd = Twist()
            cmd.linear.x = max(min(1.5 * remaining, 1.5), 0.2)
            self.cmd_pub.publish(cmd)

        self.stop_turtle()

    def call_clear_service(self):
        """Bonus: Cizime baslamadan once /clear servisini cagirir."""
        if not self.clear_client.wait_for_service(timeout_sec=2.0):
            self.get_logger().warn('/clear servisi bulunamadi, devam ediliyor.')
            return
        req = Empty.Request()
        future = self.clear_client.call_async(req)
        rclpy.spin_until_future_complete(self, future, timeout_sec=2.0)
        self.get_logger().info('Bonus: /clear servisi cagrildi, ekran temizlendi.')

    def draw_star(self):
        # 1. Baslangic noktasina git ve yonu 0 derece yap
        self.go_to_goal(3.0, 3.0, 0.0)
        time.sleep(0.2)

        # 2. Bonus: Cizim oncesi ekrani temizle
        self.call_clear_service()
        time.sleep(0.2)

        # 3. 5 koseli yildiz cizimi (5 kez kenar birim ileri, 144 derece sola don)
        turn_step = math.radians(144.0)
        current_target_theta = 0.0

        self.get_logger().info(f'5 koseli yildiz cizimi basliyor (kenar={self.kenar})...')
        for i in range(1, 6):
            self.move_forward(self.kenar)
            time.sleep(0.1)
            current_target_theta = self.normalize_angle(current_target_theta + turn_step)
            self.rotate_to_angle(current_target_theta)
            time.sleep(0.1)
            self.get_logger().info(f'Kenar {i}/5 tamamlandi.')

        self.get_logger().info('Yildiz cizimi basariyla tamamlandi!')


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizici()
    try:
        node.draw_star()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_turtle()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
