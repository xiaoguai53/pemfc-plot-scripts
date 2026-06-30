import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib import rcParams
from matplotlib.ticker import MaxNLocator, AutoMinorLocator

# ==========================================
# 1. 科研风格设置 (保持不变)
# ==========================================
config = {
    "font.family": 'serif',
    "font.serif": ['Times New Roman'],
    "font.size": 12,
    "axes.unicode_minus": False,
    "xtick.direction": 'in',
    "ytick.direction": 'in',
    "xtick.top": True,
    "ytick.right": True,
    "lines.linewidth": 1.5,
    "axes.linewidth": 1.2,
}
rcParams.update(config)

# ==========================================
# 2. 数据准备 (已修改振幅)
# ==========================================
t = np.linspace(0, 200, 5000)

freq = 0.5
# 【修改 1】振幅改为 0.5，对应正负 0.5V
amplitude = 0.5

# 模拟波形
base_wave = amplitude * np.sign(np.sin(2 * np.pi * freq * t))
window_size = 60
base_wave = np.convolve(base_wave, np.ones(window_size)/window_size, mode='same')

# 【修改 2】按比例缩小噪声，保持视觉整洁 (从0.2改为0.015)
noise = np.random.normal(0, 0.015, len(t))
voltage_data = base_wave + noise
time_data = t

# --- 自动计算 Y 轴显示范围 (逻辑保持不变，会自动适配小数) ---
y_min = np.min(voltage_data)
y_max = np.max(voltage_data)
y_range = y_max - y_min
# 上下预留 15% 的空间，让波形位于正中
ylim_bottom = y_min - 0.15 * y_range
ylim_top = y_max + 0.15 * y_range

# ==========================================
# 3. 绘图逻辑
# ==========================================

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 8))
plt.subplots_adjust(hspace=0.3)

# --- (a) 整体曲线 ---
ax1.plot(time_data, voltage_data, color='#1f77b4', linewidth=1)
ax1.set_xlim(0, 200)

# 应用自动计算的Y轴范围 (大约是 -0.6 到 0.6)
ax1.set_ylim(ylim_bottom, ylim_top)

# 细化刻度：MaxNLocator 会自动选择合适的小数间隔 (如 0.2 或 0.1)
ax1.yaxis.set_major_locator(MaxNLocator(nbins=10))
ax1.yaxis.set_minor_locator(AutoMinorLocator())

ax1.set_xlabel('Time/s')
ax1.set_ylabel('Voltage/V')

# --- (b) 局部曲线 (50-60s) ---
mask = (time_data >= 50) & (time_data <= 60)
t_zoom = time_data[mask]
v_zoom = voltage_data[mask]

ax2.plot(t_zoom, v_zoom, color='#1f77b4', linewidth=1.5)

ax2.set_xlim(50, 60)
ax2.set_ylim(ylim_bottom, ylim_top) # 保持一致的纵坐标范围

# 同样细化局部图的刻度
ax2.yaxis.set_major_locator(MaxNLocator(nbins=10))
ax2.yaxis.set_minor_locator(AutoMinorLocator())

ax2.set_xlabel('Time/s')
ax2.set_ylabel('Voltage/V')

# ==========================================
# 4. 输出
# ==========================================
plt.show()