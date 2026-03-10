import smbus2
import numpy as np
import time

class MPU6050:
    def __init__(self, addr=0x68):
        self.bus = smbus2.SMBus(1)
        self.addr = addr
        # 唤醒传感器
        self.bus.write_byte_data(self.addr, 0x6B, 0)
        # 设置加速度量程 ±2g
        self.bus.write_byte_data(self.addr, 0x1C, 0x00)
        # 设置陀螺仪量程 ±250°/s
        self.bus.write_byte_data(self.addr, 0x1B, 0x00)
        time.sleep(0.1)
        print(f"MPU6050 初始化完成，地址: 0x{addr:02X}")

    def _read_word(self, reg):
        high = self.bus.read_byte_data(self.addr, reg)
        low  = self.bus.read_byte_data(self.addr, reg + 1)
        val  = (high << 8) + low
        if val >= 0x8000:
            val -= 65536
        return val

    def get_data(self):
        """返回 ax,ay,az (m/s²),  gx,gy,gz (rad/s)"""
        ax = self._read_word(0x3B) / 16384.0 * 9.81
        ay = self._read_word(0x3D) / 16384.0 * 9.81
        az = self._read_word(0x3F) / 16384.0 * 9.81
        gx = self._read_word(0x43) / 131.0 * np.pi / 180
        gy = self._read_word(0x45) / 131.0 * np.pi / 180
        gz = self._read_word(0x47) / 131.0 * np.pi / 180
        return ax, ay, az, gx, gy, gz

    def calibrate(self, samples=200):
        """静止校准，返回各轴偏置"""
        print(f"校准中，请保持静止...")
        data = []
        for _ in range(samples):
            data.append(self.get_data())
            time.sleep(0.01)
        data = np.array(data)
        bias = data.mean(axis=0)
        # z轴加速度减去重力
        bias[2] -= 9.81
        print(f"校准完成，偏置: {bias}")
        return bias


if __name__ == '__main__':
    imu = MPU6050()
    bias = imu.calibrate()
    print("\n实时数据（已校准）：")
    for _ in range(20):
        raw = np.array(imu.get_data())
        cal = raw - bias
        print(f"加速度: {cal[:3]} m/s²  |  陀螺仪: {cal[3:]} rad/s")
        time.sleep(0.1)