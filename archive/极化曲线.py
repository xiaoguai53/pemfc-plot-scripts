# -*- coding: utf-8 -*-
"""
Nature-style polarization curve (marker+line) - Updated Data
Author: <your name>
Date  : 2025-12-30
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# --------------------------------------------------------
# 1. 更新后的数据
# --------------------------------------------------------
# 电流密度 (A cm⁻²)
j = np.array([
    0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.4, 1.5,
    1.6, 1.7, 1.8, 1.9, 2, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3, 3.1,
    3.2, 3.3, 3.4, 3.5, 3.6
])

# 电压 (V)
U = np.array([
    0.964, 0.858, 0.829, 0.801, 0.78, 0.765, 0.748, 0.734, 0.72, 0.709, 0.697,
    0.689, 0.675, 0.665, 0.653, 0.643, 0.632, 0.62, 0.607, 0.593, 0.579, 0.563,
    0.55, 0.536, 0.521, 0.504, 0.487, 0.471, 0.454, 0.435, 0.421, 0.395, 0.382,
    0.354, 0.331, 0.299, 0.26
])

# 功率密度 (W cm⁻²)
P = U * j

# --------------------------------------------------------
# 2. 全局字体：Times New Roman
# --------------------------------------------------------
plt.style.use("default")
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.linewidth": 0.5,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.minor.width": 0.4,
    "ytick.minor.width": 0.4,
    "xtick.major.size": 2,
    "ytick.major.size": 2,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "figure.figsize": (89/25.4, 55/25.4),  # 89 mm 宽
    "figure.dpi": 300,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.01
})

# --------------------------------------------------------
# 3. 绘图
# --------------------------------------------------------
fig, ax1 = plt.subplots()

# 电压：蓝色圆圈 + 线
ax1.plot(j, U, marker="o", markersize=3, markerfacecolor="white",
         markeredgewidth=0.5, markeredgecolor="#0571b0",
         color="#0571b0", lw=0.8, label=None)

ax1.set_xlabel("Current density / A cm$^{-2}$", size=8)
ax1.set_ylabel("Voltage / V", size=8)
ax1.set_xlim(-0.1, 3.8) # 根据新数据范围调整
ax1.set_ylim(0, 1.1)

# 功率密度（右轴）：红色方块 + 线
ax2 = ax1.twinx()
ax2.plot(j, P, marker="s", markersize=3, markerfacecolor="white",
         markeredgewidth=0.5, markeredgecolor="#ca0020",
         color="#ca0020", lw=0.8, label=None)

ax2.set_ylabel("Power density / W cm$^{-2}$", size=8)
ax2.set_ylim(0, 1.5) # 功率峰值约 1.26，故设为 1.5

# 去网格、全边框
ax1.grid(False)
ax2.grid(False)
for spine in ["left", "right", "top", "bottom"]:
    ax1.spines[spine].set_visible(True)
    ax2.spines[spine].set_visible(True)

plt.tight_layout()
plt.show()

# --------------------------------------------------------
# 4. 保存
# --------------------------------------------------------
# fig.savefig("polarization_updated.pdf", format="pdf")
# fig.savefig("polarization_updated.png", format="png")