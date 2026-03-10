import serial
import time

class TFLuna:
    def __init__(self, port='/dev/serial0', baudrate=115200):
        self.ser = serial.Serial(port, baudrate, timeout=0.1)
        time.sleep(0.1)
        print(f"TF-Luna 初始化完成，端口: {port}")

    def get_distance(self):
        """返回距离(米)，失败返回None"""
        for _ in range(20):
            if self.ser.read(1) == b'\x59':
                if self.ser.read(1) == b'\x59':
                    data = self.ser.read(7)
                    if len(data) == 7:
                        dist_cm = data[0] + data[1] * 256
                        strength = data[2] + data[3] * 256
                        # 过滤无效数据：信号强度>100，距离>20cm
                        if strength > 100 and dist_cm > 20:
                            return dist_cm / 100.0
        return None

    def close(self):
        self.ser.close()


if __name__ == '__main__':
    tof = TFLuna()
    print("实时距离数据（对着不同距离的物体测试）：")
    try:
        for _ in range(30):
            dist = tof.get_distance()
            if dist:
                bar = '█' * int(dist * 20)
                print(f"距离: {dist:.2f} m  {bar}")
            else:
                print("距离: 无效（太近或信号弱）")
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    finally:
        tof.close()