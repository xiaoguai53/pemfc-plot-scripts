# -*- coding: utf-8 -*-
"""
Nature-style polarization curve (Final Polish)
Colors: Nature Publishing Group (Red/Blue)
Legend: Fixed to prevent obstruction (Bottom Left)
Date: 2025-12-31
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from scipy.interpolate import make_interp_spline

# --------------------------------------------------------
# 1. 数据准备 (Data Preparation)
# --------------------------------------------------------

# Group 1 Data
j1 = np.array([
    0.0022, 0.077996, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8,
    0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.699992, 1.799996,
    1.899996, 1.999996, 2.099992, 2.2, 2.299996, 2.399996, 2.49998,
    2.599996, 2.7, 2.799992, 2.900036
])
U1 = np.array([
    0.9711, 0.9197, 0.8867, 0.8567, 0.8354, 0.817, 0.8009,
    0.7863, 0.7701, 0.7567, 0.7457, 0.7352, 0.7231, 0.7122,
    0.7003, 0.6926, 0.6771, 0.6614, 0.6435, 0.6275, 0.6169,
    0.6042, 0.5987, 0.5792, 0.5572, 0.5305, 0.5007, 0.4462,
    0.3694, 0.2852, 0.1541
])

# Group 3 Data (Adjusted at 1.0 A/cm2)
j3 = np.array([
    0, 0.022572, 0.079668, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4,
    1.6, 1.8, 2, 2.200004, 2.40002
])
U3 = np.array([
    1.0051, 0.9837, 0.9393, 0.8316, 0.7764, 0.7653, 0.7642,
    0.745,  # Adjusted point
    0.7175, 0.6789,
    0.6597, 0.6299, 0.5618, 0.5006, 0.2726
])

# Nature Journal Palette
# Red: #E64B35, Blue: #3C5488 (From ggsci NPG palette)
datasets = [
    (j1, U1, "Group 1", "#E64B35"),  # Nature Red
    (j3, U3, "Group 3", "#3C5488"),  # Nature Dark Blue
]

# --------------------------------------------------------
# 2. 绘图设置 (Plot Settings)
# --------------------------------------------------------
plt.style.use("default")
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],  # Keep Times as requested, or change to Arial for strict Nature style
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.linewidth": 0.8,  # 稍微加粗边框
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "figure.figsize": (90 / 25.4 * 1.2, 65 / 25.4),  # 标准单栏宽度微调
    "figure.dpi": 300,
})


# --------------------------------------------------------
# 3. 平滑函数 (Smoothing)
# --------------------------------------------------------
def get_smooth_data(x, y, points=300, k=3):
    x_new = np.linspace(x.min(), x.max(), points)
    spl = make_interp_spline(x, y, k=k)
    y_smooth = spl(x_new)
    # 防止平滑产生的过冲导致电压>1.1 或 功率<0
    y_smooth = np.clip(y_smooth, -0.1, 1.5)
    return x_new, y_smooth


# --------------------------------------------------------
# 4. 绘图逻辑 (Plotting)
# --------------------------------------------------------
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()

lines = []  # 用于收集图例句柄

for j_raw, u_raw, label_text, color_code in datasets:
    p_raw = j_raw * u_raw

    # Smooth
    j_smooth, u_smooth = get_smooth_data(j_raw, u_raw)
    _, p_smooth_curve = get_smooth_data(j_raw, p_raw)

    # Plot Voltage (Left Axis) - Line
    l, = ax1.plot(j_smooth, u_smooth,
                  color=color_code, lw=1.5, linestyle="-",
                  label=label_text)
    lines.append(l)  # 收集用于图例

    # Plot Voltage Points
    ax1.plot(j_raw, u_raw,
             marker="o", markersize=4.5, markerfacecolor="white",
             markeredgewidth=0.8, markeredgecolor=color_code,
             linestyle="None", zorder=10)

    # Plot Power (Right Axis) - Line (Dashed)
    ax2.plot(j_smooth, p_smooth_curve,
             color=color_code, lw=1.2, linestyle="--")

    # Plot Power Points
    ax2.plot(j_raw, p_raw,
             marker="s", markersize=4.5, markerfacecolor="white",
             markeredgewidth=0.8, markeredgecolor=color_code,
             linestyle="None", zorder=10)

# --------------------------------------------------------
# 5. 坐标轴与图例 (Axes & Legend)
# --------------------------------------------------------
ax1.set_xlabel("Current density (A cm$^{-2}$)")
ax1.set_ylabel("Voltage (V)")
ax2.set_ylabel("Power density (W cm$^{-2}$)")

# 设置范围 (Range)
ax1.set_xlim(-0.1, 3.2)
ax1.set_ylim(0.0, 1.1)
ax2.set_ylim(0.0, 1.4)

# 去网格
ax1.grid(False)
ax2.grid(False)

# --- 关键修改：图例位置 ---
# 位置：左下角 (Lower Left)
# 原理：此处 Current < 1.0, Power < 0.4, Voltage > 0.6
# 这是一个空白的安全区
legend = ax1.legend(handles=lines, loc='lower left',
                    bbox_to_anchor=(0.05, 0.02),  # 坐标 (x, y) 相对轴的比例
                    ncol=1,  # 单列排列，更紧凑
                    frameon=False,  # 无边框，Nature风格
                    fontsize=9,
                    handlelength=2.0)

plt.tight_layout()
plt.show()

# fig.savefig("nature_polarization_final.png", dpi=600)
# fig.savefig("nature_polarization_final.pdf", format='pdf')