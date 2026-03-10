import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib
matplotlib.rcParams['axes.unicode_minus'] = False

prop = fm.FontProperties(fname='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')

df = pd.read_csv('imu_calibration.csv')

fig, axes = plt.subplots(2, 3, figsize=(14, 8))
fig.suptitle('MPU6050校正前后对比', fontproperties=prop, fontsize=14, fontweight='bold')

labels_raw = ['ax_raw', 'ay_raw', 'az_raw', 'gx_raw', 'gy_raw', 'gz_raw']
labels_cal = ['ax_cal', 'ay_cal', 'az_cal', 'gx_cal', 'gy_cal', 'gz_cal']
titles = ['加速度X轴', '加速度Y轴', '加速度Z轴', '陀螺仪X轴', '陀螺仪Y轴', '陀螺仪Z轴']
units  = ['m/s²', 'm/s²', 'm/s²', '°/s', '°/s', '°/s']

for i, ax in enumerate(axes.flatten()):
    ax.plot(df['frame'], df[labels_raw[i]], color='#e74c3c', alpha=0.7, label='校正前', linewidth=0.8)
    ax.plot(df['frame'], df[labels_cal[i]], color='#2ecc71', alpha=0.7, label='校正后', linewidth=0.8)
    ax.set_title(titles[i], fontproperties=prop, fontsize=11)
    ax.set_xlabel('帧序号', fontproperties=prop)
    ax.set_ylabel(units[i], fontproperties=prop)
    ax.legend(prop=prop, fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='black', linewidth=0.5, linestyle='--')

plt.tight_layout()
plt.savefig('imu_calibration_comparison.png', dpi=300, bbox_inches='tight')
print("图已保存：imu_calibration_comparison.png")