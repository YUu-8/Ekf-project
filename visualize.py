import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import glob
import os

matplotlib.rcParams['font.family'] = 'DejaVu Sans'

# 找最新的log文件
files = glob.glob('log_*.csv')
latest = max(files, key=os.path.getctime)
print(f"读取数据: {latest}")
df = pd.read_csv(latest)
df = df.apply(pd.to_numeric, errors='coerce')

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
fig.suptitle('EKF Fusion Localization Results', fontsize=14, fontweight='bold')

# 1. 3D轨迹
ax = fig.add_subplot(2, 3, 1, projection='3d')
ax.plot(df['x'], df['y'], df['z'], 'b-', linewidth=1.5, label='EKF Trajectory')
ax.scatter(df['x'].iloc[0], df['y'].iloc[0], df['z'].iloc[0],
           c='green', s=100, marker='o', label='Start')
ax.scatter(df['x'].iloc[-1], df['y'].iloc[-1], df['z'].iloc[-1],
           c='red', s=100, marker='x', label='End')
ax.set_xlabel('X (m)')
ax.set_ylabel('Y (m)')
ax.set_zlabel('Z (m)')
ax.set_title('3D Trajectory')
ax.legend(fontsize=8)
axes[0, 0].remove()

# 2. XYZ位置随时间
ax2 = axes[0, 1]
ax2.plot(df['time'], df['x'], label='X', color='red')
ax2.plot(df['time'], df['y'], label='Y', color='green')
ax2.plot(df['time'], df['z'], label='Z', color='blue')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Position (m)')
ax2.set_title('Position over Time')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 3. ToF vs EKF高度对比
ax3 = axes[0, 2]
ax3.plot(df['time'], df['z'], label='EKF Z', color='blue', linewidth=2)
ax3.plot(df['time'], df['tof_raw'], label='ToF Raw',
         color='orange', alpha=0.7, linestyle='--')
ax3.set_xlabel('Time (s)')
ax3.set_ylabel('Height (m)')
ax3.set_title('ToF Raw vs EKF Height')
ax3.legend()
ax3.grid(True, alpha=0.3)

# 4. 姿态角
ax4 = axes[1, 0]
ax4.plot(df['time'], df['roll'],  label='Roll',  color='red')
ax4.plot(df['time'], df['pitch'], label='Pitch', color='green')
ax4.plot(df['time'], df['yaw'],   label='Yaw',   color='blue')
ax4.set_xlabel('Time (s)')
ax4.set_ylabel('Angle (deg)')
ax4.set_title('Attitude (Roll / Pitch / Yaw)')
ax4.legend()
ax4.grid(True, alpha=0.3)

# 5. 速度
ax5 = axes[1, 1]
ax5.plot(df['time'], df['vx'], label='Vx', color='red')
ax5.plot(df['time'], df['vy'], label='Vy', color='green')
ax5.plot(df['time'], df['vz'], label='Vz', color='blue')
ax5.set_xlabel('Time (s)')
ax5.set_ylabel('Velocity (m/s)')
ax5.set_title('Velocity over Time')
ax5.legend()
ax5.grid(True, alpha=0.3)

# 6. EKF协方差收敛
ax6 = axes[1, 2]
ax6.plot(df['time'], df['P_trace'], color='purple', linewidth=1.5)
ax6.set_xlabel('Time (s)')
ax6.set_ylabel('Trace(P)')
ax6.set_title('EKF Covariance Convergence')
ax6.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('ekf_results.png', dpi=150, bbox_inches='tight')
print("图表已保存: ekf_results.png")
plt.show()