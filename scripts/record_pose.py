import sys, rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped as Pose

rclpy.init()
node = rclpy.create_node("pose_recorder")
out = open(sys.argv[1], "w")

def save(m):
    t, p, q = m.header.stamp, m.pose.pose.position, m.pose.pose.orientation
    out.write(f"{t.sec}.{t.nanosec:09d} {p.x} {p.y} {p.z} {q.x} {q.y} {q.z} {q.w}\n")
    out.flush()

node.create_subscription(Pose, "/ov_msckf/poseimu", save, 1000)
rclpy.spin(node)
