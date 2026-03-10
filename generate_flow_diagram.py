import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis('off')

# 传感器框
sensors = [
    (1, 5, 'IMU\nMPU6050\n100Hz', '#AED6F1'),
    (1, 3, 'ToF\nTF-Luna\n100Hz', '#A9DFBF'),
    (1, 1, '摄像头\nPi Camera\n30fps', '#F9E79F'),
]
for x, y, label, color in sensors:
    ax.add_patch(plt.Rectangle((x-0.8, y-0.5), 1.6, 1,
                 facecolor=color, edgecolor='gray', linewidth=1.5))
    ax.text(x, y, label, ha='center', va='center', fontsize=9)

# 中间处理框
ax.add_patch(plt.Rectangle((3.8, 2.2), 2, 1.6,
             facecolor='#D7BDE2', edgecolor='gray', linewidth=1.5))
ax.text(4.8, 3.0, '主循环\n100Hz', ha='center', va='center', fontsize=9)

# 光流框
ax.add_patch(plt.Rectangle((3.8, 0.5), 2, 0.9,
             facecolor='#FDEBD0', edgecolor='gray', linewidth=1.5))
ax.text(4.8, 0.95, '光流计算\nOpenCV', ha='center', va='center', fontsize=9)

# EKF框
ax.add_patch(plt.Rectangle((7, 1.5), 2, 3,
             facecolor='#FADBD8', edgecolor='gray', linewidth=2))
ax.text(8, 3.0, 'EKF\n状态估计器', ha='center', va='center', fontsize=10, fontweight='bold')

# 输出框
ax.add_patch(plt.Rectangle((7, 0.2), 2, 0.9,
             facecolor='#D5DBDB', edgecolor='gray', linewidth=1.5))
ax.text(8, 0.65, '位置/姿态输出', ha='center', va='center', fontsize=9)

# 箭头
arrows = [
    (1.8, 5.0, 3.8, 3.5),   # IMU -> 主循环
    (1.8, 3.0, 3.8, 3.0),   # ToF -> 主循环
    (1.8, 1.0, 3.8, 1.0),   # 摄像头 -> 光流
    (5.8, 3.0, 7.0, 3.0),   # 主循环 -> EKF
    (5.8, 0.95, 7.0, 2.0),  # 光流 -> EKF
    (8.0, 1.5, 8.0, 1.1),   # EKF -> 输出
]
for x1, y1, x2, y2 in arrows:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color='#555555', lw=1.5))

# 标注
ax.text(6.3, 3.3, 'IMU预测', fontsize=8, color='#555555')
ax.text(6.3, 2.7, 'ToF更新(z)', fontsize=8, color='#555555')
ax.text(6.3, 2.1, '视觉更新(vx,vy)', fontsize=8, color='#555555')

ax.text(4.8, 5.3, '图2-2 系统数据流程图', ha='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('flow_diagram.png', dpi=150, bbox_inches='tight')
print("flow_diagram.png 已保存")