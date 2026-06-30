# -*- coding: utf-8 -*-
"""
Nature-style Polarization Curve (Point-Line for BOTH Voltage & Power)
Comparison: 0 vs 50 Cold Start Cycles
Legend Position: Calculated 'Gap' to avoid overlap
Date: 2025-12-31
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# --------------------------------------------------------
# 1. 数据准备
# --------------------------------------------------------

# Group 1: 0 Cycles (Initial)
j_0 = np.array([
    0.0022, 0.077996, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8,
    0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.699992, 1.799996,
    1.899996, 1.999996, 2.099992, 2.2, 2.299996, 2.399996, 2.49998,
    2.599996, 2.7, 2.799992, 2.900036
])
U_0 = np.array([
    0.9711, 0.9197, 0.8867, 0.8567, 0.8354, 0.817, 0.8009,
    0.7863, 0.7701, 0.7567, 0.7457, 0.7352, 0.7231, 0.7122,
    0.7003, 0.6926, 0.6771, 0.6614, 0.6435, 0.6275, 0.6169,
    0.6042, 0.5987, 0.5792, 0.5572, 0.5305, 0.5007, 0.4462,
    0.3694, 0.2852, 0.1541
])

# 50 Cycles (模拟 1.5% 衰减)
decay_rate = 0.015
U_50 = U_0 * (1 - decay_rate)
j_50 = j_0

# Nature 配色方案 (NPG Style)
c_blue = '#4DBBD5'  # 0 cycles
c_red = '#E64B35'  # 50 cycles

datasets = [
    # Label, Color, VoltageData, CurrentData
    ("0 cycles", c_blue, U_0, j_0),
    ("50 cycles", c_red, U_50, j_50),
]

# --------------------------------------------------------
# 2. 绘图样式设置
# --------------------------------------------------------
plt.style.use("default")
rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "font.size": 8,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.direction": "in", "ytick.direction": "in",
    "xtick.top": True, "ytick.right": True,
    "figure.figsize": (3.5, 2.8),  # 标准单栏尺寸
    "figure.dpi": 300,
})

# --------------------------------------------------------
# 3. 绘图执行
# --------------------------------------------------------
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()

# 循环绘制
for label, color, U, j in datasets:
    P = j * U  # 计算功率密度

    # --- 绘制电压曲线 (左轴) ---
    # 样式：实线 + 空心圆点 (Circle)
    ax1.plot(j, U,
             marker='o', markersize=4,
             markerfacecolor="white",
             markeredgewidth=0.8, markeredgecolor=color,
             color=color, lw=1.0, linestyle="-",
             label=label, zorder=10)

    # --- 绘制功率曲线 (右轴) ---
    # 样式：虚线 + 空心方块 (Square) -> *现在加上了数据点*
    ax2.plot(j, P,
             marker='s', markersize=4,
             markerfacecolor="white",
             markeredgewidth=0.8, markeredgecolor=color,
             color=color, lw=1.0, linestyle="--",
             alpha=0.9, zorder=10)

# --------------------------------------------------------
# 4. 坐标轴与装饰
# --------------------------------------------------------
ax1.set_xlabel("Current density (A cm$^{-2}$)")
ax1.set_ylabel("Voltage (V)")
ax2.set_ylabel("Power density (W cm$^{-2}$)")

ax1.set_xlim(0, 3.1)
ax1.set_ylim(0.0, 1.1)
ax2.set_ylim(0.0, 1.4)

# --- 图例设置 (关键修改) ---
# 寻找空窗区：
# 在 Current=0.5 附近，Voltage~0.8 (高)，Power~0.4 (低)。
# 这个区域位于左侧中部，正好是两条曲线张开的“嘴巴”里。
# bbox_to_anchor=(0.25, 0.45) 大致对应 x=25%, y=45% 的位置
ax1.legend(loc="center left",
           bbox_to_anchor=(0.18, 0.40),  # 精确控制坐标
           frameon=False,
           fontsize=7,
           handlelength=2.0)

plt.tight_layout()
plt.show()

# fig.savefig("nature_pemfc_markers.pdf", dpi=600)