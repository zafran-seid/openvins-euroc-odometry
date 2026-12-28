import csv, os, cv2, rosbag2_py
from rclpy.serialization import serialize_message
from sensor_msgs.msg import Image, Imu

home = os.path.expanduser("~/datasets")
mav = home + "/raw/V1_01_easy/mav0"

def rows(sensor):
    with open(f"{mav}/{sensor}/data.csv") as f:
        return [r for r in csv.reader(f) if r and not r[0].startswith("#")]

items = [(int(r[0]), "/imu0", r) for r in rows("imu0")]
for c in ("cam0", "cam1"):
    items += [(int(r[0]), f"/{c}/image_raw", r) for r in rows(c)]
items.sort(key=lambda x: x[0])

w = rosbag2_py.SequentialWriter()
w.open(rosbag2_py.StorageOptions(uri=home + "/V1_01_easy", storage_id="sqlite3"),
       rosbag2_py.ConverterOptions("cdr", "cdr"))
for name, kind in [("/imu0", "Imu"), ("/cam0/image_raw", "Image"), ("/cam1/image_raw", "Image")]:
    w.create_topic(rosbag2_py.TopicMetadata(name=name, type="sensor_msgs/msg/" + kind,
                                            serialization_format="cdr"))

for t, topic, r in items:
    if topic == "/imu0":
        m = Imu()
        g, a = m.angular_velocity, m.linear_acceleration
        g.x, g.y, g.z, a.x, a.y, a.z = map(float, r[1:7])
        m.header.frame_id = "imu0"
    else:
        cam = topic.split("/")[1]
        img = cv2.imread(f"{mav}/{cam}/data/{r[1].strip()}", cv2.IMREAD_GRAYSCALE)
        m = Image(height=img.shape[0], width=img.shape[1], encoding="mono8", step=img.shape[1])
        m.data = img.tobytes()
        m.header.frame_id = cam
    m.header.stamp.sec, m.header.stamp.nanosec = divmod(t, 10**9)
    w.write(topic, serialize_message(m), t)
print("done:", len(items), "messages")
