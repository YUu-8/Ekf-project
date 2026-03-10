import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib
matplotlib.rcParams['axes.unicode_minus'] = False

prop = fm.FontProperties(fname='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
df = pd.read_csv('motion_test.csv')

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('手持移动测试', fontproperties=prop, fontsize=14, fontweight='bold')

# xy轨迹
ax1 = axes[0, 0]
ax1.plot(df['x'], df['y'], color='#2980b9', linewidth=1.2)
ax1.scatter(df['x'].iloc[0], df['y'].iloc[0], color='green', s=60, zorder=5, label='起点')
ax1.scatter(df['x'].iloc[-1], df['y'].iloc[-1], color='red', s=60, zorder=5, label='终点')
ax1.set_title('水平轨迹 (x-y)', fontproperties=prop)
ax1.set_xlabel('x (m)', fontproperties=prop)
ax1.set_ylabel('y (m)', fontproperties=prop)
ax1.legend(prop=prop)
ax1.grid(True, alpha=0.3)
ax1.set_aspect('equal')

# 位置随时间
ax2 = axes[0, 1]
ax2.plot(df['time'], df['x'], label='x', linewidth=0.8)
ax2.plot(df['time'], df['y'], label='y', linewidth=0.8)
ax2.plot(df['time'], df['z'], label='z', linewidth=0.8)
ax2.set_title('位置估计', fontproperties=prop)
ax2.set_xlabel('时间 (s)', fontproperties=prop)
ax2.set_ylabel('位置 (m)', fontproperties=prop)
ax2.legend(prop=prop)
ax2.grid(True, alpha=0.3)

# 姿态角
ax3 = axes[1, 0]
ax3.plot(df['time'], df['roll'], label='滚转角', linewidth=0.8)
ax3.plot(df['time'], df['pitch'], label='俯仰角', linewidth=0.8)
ax3.plot(df['time'], df['yaw'], label='偏航角', linewidth=0.8)
ax3.set_title('姿态角估计', fontproperties=prop)
ax3.set_xlabel('时间 (s)', fontproperties=prop)
ax3.set_ylabel('角度 (°)', fontproperties=prop)
ax3.legend(prop=prop)
ax3.grid(True, alpha=0.3)

# ToF高度
ax4 = axes[1, 1]
ax4.plot(df['time'], df['tof_raw'], color='#e74c3c', linewidth=0.8, label='ToF原始值')
ax4.plot(df['time'], df['z'], color='#2ecc71', linewidth=0.8, label='EKF估计z')
ax4.set_title('ToF高度与EKF估计对比', fontproperties=prop)
ax4.set_xlabel('时间 (s)', fontproperties=prop)
ax4.set_ylabel('高度 (m)', fontproperties=prop)
ax4.legend(prop=prop)
ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('motion_test.png', dpi=300, bbox_inches='tight')
print("图已保存：motion_test.png")