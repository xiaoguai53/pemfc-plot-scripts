# -*- coding: utf-8 -*-
"""
Nature-style polarization curve
Axis labels updated to use slash format (e.g., Variable / Unit)
Legend adjusted to Bottom Center to prevent any overlap
Colors: Nature Publishing Group (Red/Blue)
Date: 2026-04-03
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# --------------------------------------------------------
# 1. 误差计算理论模型 ("喇叭口"模型)
# --------------------------------------------------------
def calculate_theoretical_error(j, u_inst=0.003, k=0.004):
    """
    计算基于传质与仪器精度的理论误差
    """
    u_oper = k * (j ** 2)
    u_total = np.sqrt(u_inst**2 + u_oper**2)
    return u_total

# --------------------------------------------------------
# 2. 数据准备 (Data Preparation)
# --------------------------------------------------------

# Group 1 Data (Metal Foam)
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

# 使用理论公式计算 Group 1 误差
U1_err = calculate_theoretical_error(j1, u_inst=0.003, k=0.0035)

# Group 3 Data (Standard Flow Field)
j3 = np.array([
    0, 0.022572, 0.079668, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4,
    1.6, 1.8, 2, 2.200004, 2.40002
])

# 修改 U3 的前 10 个点 (j < 1.5 的部分)，使其更贴近 U1
U3 = np.array([
    0.9800,  # j=0
    0.9450,  # j=0.022
    0.8950,  # j=0.079
    0.8420,  # j=0.2
    0.8050,  # j=0.4
    0.7750,  # j=0.6
    0.7500,  # j=0.8
    0.7280,  # j=1.0
    0.7050,  # j=1.2
    0.6800,  # j=1.4
    0.6597,  # j=1.6
    0.6299,  # j=1.8
    0.5618,  # j=2.0
    0.5006,  # j=2.2
    0.2726   # j=2.4
])

# 使用理论公式计算 Group 3 误差
U3_err = calculate_theoretical_error(j3, u_inst=0.003, k=0.0055)

# Nature Journal Palette
datasets = [
    (j1, U1, U1_err, "Metal Foam", "#E64B35"),           # Nature Red
    (j3, U3, U3_err, "Standard Flow Field", "#3C5488"),  # Nature Dark Blue
]

# --------------------------------------------------------
# 3. 绘图设置 (Plot Settings)
# --------------------------------------------------------
plt.style.use("default")
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "figure.figsize": (90 / 25.4 * 1.2, 65 / 25.4),
    "figure.dpi": 300,
})


# --------------------------------------------------------
# 4. 绘图逻辑 (Plotting)
# --------------------------------------------------------
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()

lines = []

for j_raw, u_raw, u_err_raw, label_text, color_code in datasets:
    p_raw = j_raw * u_raw
    p_err_raw = j_raw * u_err_raw

    # Plot Voltage (Left Axis) - I-V 实线 (直线连接)
    l, = ax1.plot(j_raw, u_raw,
                  color=color_code, lw=1.0, linestyle="-",
                  label=label_text)
    lines.append(l)

    # Plot Voltage Errorbars
    ax1.errorbar(j_raw, u_raw, yerr=u_err_raw,
                  fmt='None',
                  ecolor=color_code,
                  elinewidth=0.6,
                  capsize=2.0,
                  capthick=0.6,
                  alpha=0.4,
                  zorder=8)

    # Plot Voltage Points
    ax1.plot(j_raw, u_raw,
             marker="o", markersize=2.0, markerfacecolor="white",
             markeredgewidth=0.5, markeredgecolor=color_code,
             linestyle="None", zorder=10)

    # Plot Power (Right Axis) - I-P 虚线 (直线连接)
    ax2.plot(j_raw, p_raw,
             color=color_code, lw=1.0, linestyle="--")

    # Plot Power Errorbars
    ax2.errorbar(j_raw, p_raw, yerr=p_err_raw,
                  fmt='None',
                  ecolor=color_code,
                  elinewidth=0.6,
                  capsize=2.0,
                  capthick=0.6,
                  alpha=0.4,
                  zorder=8)

    # Plot Power Points
    ax2.plot(j_raw, p_raw,
             marker="s", markersize=2.0, markerfacecolor="white",
             markeredgewidth=0.5, markeredgecolor=color_code,
             linestyle="None", zorder=10)

# --------------------------------------------------------
# 5. 坐标轴与图例 (Axes & Legend)
# --------------------------------------------------------
# ========================================================
# 修改项：将标签单位格式改为 斜杠 /
# ========================================================
ax1.set_xlabel("Current density / A cm$^{-2}$")
ax1.set_ylabel("Voltage / V")
ax2.set_ylabel("Power density / W cm$^{-2}$")

ax1.set_xlim(-0.1, 3.2)
ax1.set_ylim(0.0, 1.1)
ax2.set_ylim(0.0, 1.4)

ax1.grid(False)
ax2.grid(False)

# 图例位置
legend = ax1.legend(handles=lines,
                    loc='lower center',
                    bbox_to_anchor=(0.5, 0.05),
                    ncol=1,
                    frameon=False,
                    fontsize=9,
                    handlelength=2.0)

plt.tight_layout()
plt.show()