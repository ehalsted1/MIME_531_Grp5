import rclpy, cv2, numpy as np
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

def label(img, text):
    cv2.putText(img, text, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    return img

class Vision(Node):
    def __init__(self):
        super().__init__("vision")
        self.bridge = CvBridge()
        self.create_subscription(Image, "/camera", self.cb, 1)
        self.pub_debug = self.create_publisher(Image, "/camera/debug", 1)
        self.pub_mask = self.create_publisher(Image, "/camera/mask", 1)
        self.kernel = np.ones((5, 5), np.uint8)

        cv2.namedWindow("controls", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("controls", 400, 100)
        for name, init, top in [("H width", 10, 30), ("S min", 120, 255), ("V min", 70, 255)]:
            cv2.createTrackbar(name, "controls", init, top, lambda v: None)

    def cb(self, msg):
        raw = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        h, w = raw.shape[:2]
        hw = cv2.getTrackbarPos("H width", "controls")
        smin = cv2.getTrackbarPos("S min", "controls")
        vmin = cv2.getTrackbarPos("V min", "controls")

        # Red wraps around the hue axis, so threshold both ends
        hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (0, smin, vmin), (hw, 255, 255)) | \
               cv2.inRange(hsv, (180 - hw, smin, vmin), (180, 255, 255))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)

        out = raw.copy()
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if cnts:
            c = max(cnts, key=cv2.contourArea)
            (x, y), r = cv2.minEnclosingCircle(c)
            cv2.circle(out, (int(x), int(y)), int(r), (0, 255, 0), 2)
            cv2.drawMarker(out, (int(x), int(y)), (0, 255, 0), cv2.MARKER_CROSS, 12, 2)
            cv2.putText(out, f"center=({int(x)},{int(y)}) r={int(r)}px", (8, h - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
        else:
            cv2.putText(out, "no detection", (8, h - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)

        mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        panel = np.hstack([label(raw.copy(), "raw"), label(mask_bgr, "mask"), label(out.copy(), "detection")])
        cv2.imshow("vision", panel)
        cv2.waitKey(1)

        self.pub_debug.publish(self.bridge.cv2_to_imgmsg(out, "bgr8"))
        self.pub_mask.publish(self.bridge.cv2_to_imgmsg(mask, "mono8"))

rclpy.init()
rclpy.spin(Vision())
