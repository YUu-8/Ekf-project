import numpy as np

class EKF:
    """
    状态向量 x (9维):
    [x, y, z, vx, vy, vz, roll, pitch, yaw]
     0  1  2   3   4   5    6     7     8
    单位: 位置(m), 速度(m/s), 角度(rad)
    """
    def __init__(self):
        self.x = np.zeros(9)
        self.P = np.eye(9) * 0.1

        # 过程噪声 Q
        self.Q = np.diag([
            0.0001, 0.0001, 0.0001,  # 位置噪声调小
            0.001,  0.001,  0.001,   # 速度噪声调小
            0.0001, 0.0001, 0.0001   # 角度噪声调小
        ])

        # 观测噪声
        self.R_tof = np.array([[0.02]])      # ToF高度噪声
        self.R_vis = np.diag([0.01, 0.01])  # 视觉速度噪声

    def predict(self, ax, ay, az, gx, gy, gz, dt):
        """IMU预测步骤"""
        roll  = self.x[6]
        pitch = self.x[7]

        # 姿态积分
        self.x[6] += gx * dt
        self.x[7] += gy * dt
        self.x[8] += gz * dt

        # 去重力，转换加速度到世界系
        g = 9.81
        ax_w = ax - g * (-np.sin(pitch))
        ay_w = ay - g * (np.cos(pitch) * np.sin(roll))
        az_w = az - g * (np.cos(pitch) * np.cos(roll))

        # 速度积分
        self.x[3] += ax_w * dt
        self.x[4] += ay_w * dt
        self.x[5] += az_w * dt

        # 位置积分
        self.x[0] += self.x[3] * dt
        self.x[1] += self.x[4] * dt
        self.x[2] += self.x[5] * dt

        # 协方差预测
        F = np.eye(9)
        F[0, 3] = dt
        F[1, 4] = dt
        F[2, 5] = dt
        self.P = F @ self.P @ F.T + self.Q

    def update_tof(self, dist_m):
        """ToF高度更新"""
        H = np.zeros((1, 9))
        H[0, 2] = 1.0
        self._update(np.array([dist_m]), H, self.R_tof)

    def update_vision(self, vx, vy):
        """视觉速度更新"""
        H = np.zeros((2, 9))
        H[0, 3] = 1.0
        H[1, 4] = 1.0
        self._update(np.array([vx, vy]), H, self.R_vis)

    def _update(self, z, H, R):
        """通用EKF更新"""
        y = z - H @ self.x
        S = H @ self.P @ H.T + R
        K = self.P @ H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(9) - K @ H) @ self.P

    def get_position(self):
        return self.x[0], self.x[1], self.x[2]

    def get_velocity(self):
        return self.x[3], self.x[4], self.x[5]

    def get_attitude_deg(self):
        return (np.degrees(self.x[6]),
                np.degrees(self.x[7]),
                np.degrees(self.x[8]))