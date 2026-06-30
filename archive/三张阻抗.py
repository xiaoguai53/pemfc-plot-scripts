import pandas as pd
import matplotlib.pyplot as plt
import io
import numpy as np
from scipy import optimize
from matplotlib.ticker import AutoMinorLocator

# ==========================================
# 1. 数据准备
# ==========================================

data_2a_str = """Zreal    Neg_Zimag
2.20E-03    4.53E-05
2.22E-03    2.01E-04
2.25E-03    3.42E-04
2.28E-03    4.93E-04
2.33E-03    6.68E-04
2.44E-03    1.09E-03
2.64E-03    1.67E-03
3.01E-03    2.48E-03
3.70E-03    3.54E-03
4.88E-03    4.75E-03
5.92E-03    5.46E-03
6.85E-03    5.91E-03
8.11E-03    6.18E-03
9.33E-03    6.30E-03
1.04E-02    6.36E-03
1.13E-02    6.49E-03
1.25E-02    6.59E-03
1.37E-02    6.60E-03
1.50E-02    6.35E-03
1.63E-02    5.84E-03
1.73E-02    5.15E-03
1.81E-02    4.33E-03
1.87E-02    3.50E-03
1.90E-02    2.78E-03
1.93E-02    2.10E-03"""

data_1a_str = """Zreal    Neg_Zimag
2.32E-03    -7.25E-05
2.45E-03    4.45E-05
2.71E-03    8.75E-04
2.98E-03    1.27E-03
3.45E-03    1.72E-03
3.76E-03    1.97E-03
4.14E-03    2.17E-03
4.58E-03    2.30E-03
5.22E-03    2.40E-03
5.61E-03    2.36E-03
6.08E-03    2.30E-03
6.45E-03    2.07E-03
6.75E-03    1.98E-03
7.07E-03    1.76E-03
7.35E-03    1.58E-03
7.58E-03    1.43E-03
7.69E-03    1.41E-03
7.89E-03    1.21E-03
8.06E-03    1.13E-03
8.24E-03    9.57E-04
8.33E-03    7.38E-04
8.49E-03    4.49E-04
8.52E-03    3.75E-04
8.50E-03    2.11E-04"""

data_01a_str = """Zreal    Neg_Zimag
6.66E-03    1.25E-04
7.16E-03    1.77E-03
8.48E-03    2.02E-03
9.51E-03    3.62E-03
1.02E-02    4.81E-03
1.18E-02    5.68E-03
1.29E-02    6.73E-03
1.54E-02    7.71E-03
1.84E-02    8.69E-03
2.23E-02    9.24E-03
2.49E-02    9.81E-03
2.89E-02    7.66E-03
3.02E-02    4.72E-03
3.24E-02    6.57E-03
3.26E-02    4.27E-03
3.24E-02    2.46E-03
3.33E-02    1.70E-03
3.36E-02    1.04E-03
3.16E-02    3.87E-04
3.32E-02    4.25E-04
3.22E-02    7.76E-04
3.34E-02    3.97E-04"""

datasets = {
    "2 A/cm$^2$": data_2a_str,
    "1 A/cm$^2$": data_1a_str,
    "0.1 A/cm$^2$": data_01a_str
}

colors = ['#D62728', '#2CA02C', '#1F77B4']
markers = ['o', '^', 's']


# ==========================================
# 2. 核心算法 (最小二乘法圆拟合)
# ==========================================
def fit_circle(x, y):
    def calc_R(xc, yc):
        return np.sqrt((x - xc) ** 2 + (y - yc) ** 2)

    def f_2(c):
        Ri = calc_R(*c)
        return Ri - Ri.mean()

    center_estimate = np.mean(x), np.mean(y)
    center, ier = optimize.leastsq(f_2, center_estimate)
    xc, yc = center
    Ri = calc_R(xc, yc)
    R = Ri.mean()
    return xc, yc, R


# ==========================================
# 3. 绘图设置 (科研风格)
# ==========================================
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['xtick.direction'] = 'in'
plt.rcParams['ytick.direction'] = 'in'

# ==========================================
# 4. 循环生成独立图表
# ==========================================
for (label, data_str), color, marker in zip(datasets.items(), colors, markers):

    # 【改动1】：画布改为扁长型，减少纵向物理高度
    fig, ax = plt.subplots(figsize=(6, 4), dpi=300)

    # --- A. 数据处理 (乘 25) ---
    df = pd.read_csv(io.StringIO(data_str), sep='\s+', header=0)
    df['Zreal'] = df['Zreal'] * 25
    df['Neg_Zimag'] = df['Neg_Zimag'] * 25

    df_arc = df[df['Neg_Zimag'] > 0.001]

    x_data = df_arc['Zreal'].values
    y_data = df_arc['Neg_Zimag'].values

    # --- B. 绘制原始点 ---
    ax.plot(x_data, y_data,
            marker=marker,
            linestyle='',
            color=color,
            markersize=6,
            alpha=0.4,
            markeredgewidth=0)

    # --- C. 拟合与绘制曲线 ---
    x_limit_val = 0
    y_limit_val = 0

    if len(x_data) > 3:
        xc, yc, R = fit_circle(x_data, y_data)

        theta_fit = np.linspace(0, np.pi, 200)
        x_fit = xc + R * np.cos(theta_fit)
        y_fit = yc + R * np.sin(theta_fit)

        mask = y_fit >= 0
        x_fit = x_fit[mask]
        y_fit = y_fit[mask]

        ax.plot(x_fit, y_fit, '-', color=color, linewidth=2.5, label=label)

        # 【改动2】：分别计算 X 轴和 Y 轴的数据最大值
        max_x_coord = max(np.max(x_data), np.max(x_fit))
        max_y_coord = max(np.max(y_data), np.max(y_fit))

        x_limit_val = max_x_coord * 1.1  # X轴留10%边距
        y_limit_val = max_y_coord * 1.4  # Y轴留40%边距(给图例留空间)，但不再强制等于X轴

    # --- D. 坐标轴设置 ---

    ax.set_xlim(0, x_limit_val)
    ax.set_ylim(0, y_limit_val)  # Y轴现在根据数据高度自适应，不再是正方形框

    # 关键：保持物理比例一致 (1刻度X = 1刻度Y)，圆还是圆，但框变扁了
    ax.set_aspect('equal', adjustable='box')

    # 刻度设置
    ax.tick_params(which='both', top=False, right=False)
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    for spine in ax.spines.values():
        spine.set_linewidth(1.2)

    # 次刻度
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))

    ax.tick_params(which='major', width=1.2, length=5, labelsize=12)
    ax.tick_params(which='minor', width=0.8, length=2.5)

    # --- E. 标签设置 ---
    ax.set_xlabel(r"$Z_{Re}$ / $\mathrm{\Omega \cdot cm^2}$", fontsize=14)
    ax.set_ylabel(r"$-Z_{Im}$ / $\mathrm{\Omega \cdot cm^2}$", fontsize=14)

    # 图例
    ax.legend(frameon=False, fontsize=12, loc='upper right')  # 图例位置根据紧凑的Y轴可能需要微调，右上角通常是空的

    plt.tight_layout()
    plt.show()