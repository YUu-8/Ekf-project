import cv2
import numpy as np
import time
from picamera2 import Picamera2

class VisualOdometry:
    def __init__(self):
        self.cam = Picamera2()
        config = self.cam.create_preview_configuration(
            main={"format": "RGB888", "size": (320, 240)}
        )
        self.cam.configure(config)
        self.cam.start()

        self.prev_gray = None
        self.prev_pts = None
        self.focal = 160.0

        self.feature_params = dict(
            maxCorners=80,
            qualityLevel=0.3,
            minDistance=10,
            blockSize=7
        )
        self.lk_params = dict(
            winSize=(15, 15),
            maxLevel=2,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
        )
        time.sleep(1)
        print("Pi Camera 初始化完成 (picamera2)")

    def get_flow(self, dt, height=1.0):
        frame = self.cam.capture_array()
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

        if self.prev_gray is None:
            self.prev_gray = gray
            self.prev_pts = cv2.goodFeaturesToTrack(gray, **self.feature_params)
            return None, None, frame

        if self.prev_pts is None or len(self.prev_pts) < 10:
            self.prev_pts = cv2.goodFeaturesToTrack(gray, **self.feature_params)
            self.prev_gray = gray
            return None, None, frame

        curr_pts, status, _ = cv2.calcOpticalFlowPyrLK(
            self.prev_gray, gray, self.prev_pts, None, **self.lk_params)

        good_prev = self.prev_pts[status == 1]
        good_curr = curr_pts[status == 1]

        if len(good_prev) < 5:
            self.prev_gray = gray
            self.prev_pts = cv2.goodFeaturesToTrack(gray, **self.feature_params)
            return None, None, frame

        flow = good_curr - good_prev
        dx_px = np.median(flow[:, 0])
        dy_px = np.median(flow[:, 1])

        scale = height / self.focal
        vx = dx_px * scale / dt
        vy = dy_px * scale / dt

        self.prev_gray = gray
        self.prev_pts = cv2.goodFeaturesToTrack(gray, **self.feature_params)

        return vx, vy, frame

    def release(self):
        self.cam.stop()


if __name__ == '__main__':
    vo = VisualOdometry()
    print("视觉里程计测试，移动相机观察速度变化，Ctrl+C停止")
    t_prev = time.time()
    try:
        while True:
            t_now = time.time()
            dt = max(t_now - t_prev, 0.001)
            t_prev = t_now
            vx, vy, frame = vo.get_flow(dt)
            if vx is not None:
                print(f"光流速度: vx={vx:.3f}  vy={vy:.3f} m/s  特征点数: {frame.shape}")
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        vo.release()
        print("相机已关闭")