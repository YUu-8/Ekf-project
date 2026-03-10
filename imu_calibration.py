import smbus2
import numpy as np
import time
import csv

bus = smbus2.SMBus(1)
addr = 0x68
bus.write_byte_data(addr, 0x6B, 0)
time.sleep(0.1)

def read_word(reg):
    high = bus.read_byte_data(addr, reg)
    low  = bus.read_byte_data(addr, reg + 1)
    val  = (high << 8) + low
    if val >= 0x8000:
        val -= 65536
    return val

def get_data():
    ax = read_word(0x3B) / 16384.0 * 9.81
    ay = read_word(0x3D) / 16384.0 * 9.81
    az = read_word(0x3F) / 16384.0 * 9.81
    gx = read_word(0x43) / 131.0
    gy = read_word(0x45) / 131.0
    gz = read_word(0x47) / 131.0
    return ax, ay, az, gx, gy, gz

# 采集200帧原始数据
print("采集中，请保持静止...")
raw_data = []
for i in range(200):
    raw_data.append(get_data())
    time.sleep(0.01)

raw = np.array(raw_data)

# 计算零偏
bias = raw.mean(axis=0)
bias[2] -= 9.81  # z轴减去重力

print(f"零偏: {bias}")

# 校正后数据
cal_data = raw - bias

# 存CSV
with open('imu_calibration.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['frame','ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw',
                              'ax_cal','ay_cal','az_cal','gx_cal','gy_cal','gz_cal'])
    for i in range(200):
        writer.writerow([i] + list(raw[i]) + list(cal_data[i]))

print("保存完成：imu_calibration.csv")