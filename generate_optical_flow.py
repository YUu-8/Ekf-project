import cv2
import numpy as np
import matplotlib.pyplot as plt
from picamera2 import Picamera2
import time

# 采集两帧
picam2 = Picamera2()
config = picam2.create_preview_configuration(
    main={"size": (320, 240), "format": "RGB888"})
picam2.configure(config)
picam2.start()
time.sleep(0.5)

frame1 = picam2.capture_array()
time.sleep(0.1)
frame2 = picam2.capture_array()
picam2.stop()

gray1 = cv2.cvtColor(frame1, cv2.COLOR_RGB2GRAY)
gray2 = cv2.cvtColor(frame2, cv2.COLOR_RGB2GRAY)

# 提取特征点
corners = cv2.goodFeaturesToTrack(gray1, maxCorners=80,
                                   qualityLevel=0.3, minDistance=10)

# 光流追踪
next_pts, status, _ = cv2.calcOpticalFlowPyrLK(
    gray1, gray2, corners, None,
    winSize=(15, 15), maxLevel=2)

# 可视化
vis = frame1.copy()
good_old = corners[status == 1]
good_new = next_pts[status == 1]

for old, new in zip(good_old, good_new):
    a, b = old.ravel().astype(int)
    c, d = new.ravel().astype(int)
    cv2.arrowedLine(vis, (a, b), (c, d), (0, 255, 0), 2, tipLength=0.4)
    cv2.circle(vis, (a, b), 3, (255, 0, 0), -1)

plt.figure(figsize=(8, 5))
plt.imshow(vis)
plt.title('图2-3 光流特征点追踪效果示意', fontsize=11, fontweight='bold')
plt.axis('off')
plt.tight_layout()
plt.savefig('optical_flow_vis.png', dpi=150, bbox_inches='tight')
print("optical_flow_vis.png 已保存")