import numpy as np
import time
import csv
from datetime import datetime
from sensors.mpu6050 import MPU6050
from sensors.tfluna import TFLuna
from sensors.camera import VisualOdometry
from ekf import EKF

def main():
    print("=== EKF融合定位系统启动 ===")

    ekf = EKF()
    imu = MPU6050()
    tof = TFLuna()
    vo  = VisualOdometry()

    bias = imu.calibrate(samples=100)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f'log_{timestamp}.csv'
    csvfile = open(filename, 'w', newline='')
    writer = csv.writer(csvfile)
    writer.writerow([
        'time',
        'x', 'y', 'z',
        'vx', 'vy', 'vz',
        'roll', 'pitch', 'yaw',
        'tof_raw',
        'vo_vx', 'vo_vy',
        'P_trace'
    ])

    print(f"\n数据记录到: {filename}")
    print("按 Ctrl+C 停止\n")

    t_prev  = time.time()
    t_start = t_prev
    loop_count = 0
    vo_vx, vo_vy = None, None

    try:
        while True:
            t_now = time.time()
            dt = t_now - t_prev
            if dt < 0.01:
                time.sleep(0.005)
                continue
            t_prev = t_now
            elapsed = t_now - t_start
            loop_count += 1

            # 1. IMU预测
            raw = np.array(imu.get_data())
            cal = raw - bias
            ekf.predict(cal[0], cal[1], cal[2],
                        cal[3], cal[4], cal[5], dt)

            # 2. ToF更新
            tof_dist = tof.get_distance()
            if tof_dist is not None:
                ekf.update_tof(tof_dist)

            # 3. 视觉更新（每10帧一次）
            if loop_count % 10 == 0:
                height = max(ekf.x[2], 0.2)
                vo_vx, vo_vy, _ = vo.get_flow(dt, height=height)
                if vo_vx is not None:
                    ekf.update_vision(vo_vx, vo_vy)
            
            # 4. 获取结果
            px, py, pz       = ekf.get_position()
            vx, vy, vz       = ekf.get_velocity()
            roll, pitch, yaw = ekf.get_attitude_deg()
            p_trace          = float(np.trace(ekf.P))

            # 5. 终端输出（每5帧输出一次）
            if loop_count % 5 == 0:
                print(
                    f"t={elapsed:6.1f}s | "
                    f"位置: ({px:6.3f}, {py:6.3f}, {pz:6.3f})m | "
                    f"姿态: r={roll:5.1f} p={pitch:5.1f} y={yaw:5.1f}° | "
                    f"ToF: {tof_dist}m | "
                    f"P_trace: {p_trace:.4f}"
                )

            # 6. 写CSV
            writer.writerow([
                f"{elapsed:.3f}",
                f"{px:.4f}", f"{py:.4f}", f"{pz:.4f}",
                f"{vx:.4f}", f"{vy:.4f}", f"{vz:.4f}",
                f"{roll:.2f}", f"{pitch:.2f}", f"{yaw:.2f}",
                f"{tof_dist if tof_dist else ''}",
                f"{vo_vx:.4f}" if vo_vx is not None else '',
                f"{vo_vy:.4f}" if vo_vy is not None else '',
                f"{p_trace:.6f}"
            ])

    except KeyboardInterrupt:
        print(f"\n\n=== 停止 ===")
        print(f"共记录 {loop_count} 帧，数据保存到 {filename}")
    finally:
        vo.release()
        csvfile.close()

if __name__ == '__main__':
    main()