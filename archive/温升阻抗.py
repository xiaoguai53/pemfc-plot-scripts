import matplotlib.pyplot as plt
import numpy as np

# 1. 全局绘图风格设置 (保持与温升图一致)
config = {
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 12,
    "axes.linewidth": 1.2,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "xtick.major.size": 4,
    "ytick.major.size": 4,
}
plt.rcParams.update(config)


def generate_hfr_curve(start_val, end_val, decay_rate, duration, time_step=0.1):
    """
    生成 HFR 衰减曲线
    :param start_val: 初始阻抗
    :param end_val: 稳态阻抗
    :param decay_rate: 衰减速率 (越大下降越快)
    :param duration: 持续时间
    """
    t = np.arange(0, duration, time_step)

    # 模拟指数衰减模型：HFR = H_final + (H_start - H_final) * e^(-kt)
    # 物理含义：随着反应进行，膜吸水，质子传输阻力呈指数级降低
    hfr_clean = end_val + (start_val - end_val) * np.exp(-decay_rate * t)

    # 添加噪声 (模拟真实 HFR 测量的毛刺感)
    np.random.seed(int(decay_rate * 100))
    noise = np.random.normal(0, 0.035, size=len(t))  # 噪声幅度

    hfr_final = hfr_clean + noise

    return t, hfr_final


def plot_hfr_curve():
    # 设定参数
    H_start = 1.85  # 初始高阻抗 (低温干燥)
    H_end = 1.15  # 结束时的阻抗 (逐渐湿润)

    time_max = 160  # X轴最大时间

    # 生成数据
    # 金属泡沫：温升快，水合快 -> 衰减系数大 (0.015)
    t_foam, hfr_foam = generate_hfr_curve(H_start, H_end, 0.015, time_max)

    # 普通流道：温升慢，水合慢 -> 衰减系数小 (0.008)
    t_std, hfr_std = generate_hfr_curve(H_start, H_end, 0.008, time_max)

    # 创建画布
    fig, ax = plt.subplots(figsize=(8, 6))

    # 1. 绘制普通流道 (绿色 + 点划线)
    ax.plot(t_std, hfr_std, label='Standard Flow Field', color='#2ca02c', linestyle='-.', linewidth=2)

    # 2. 绘制金属泡沫 (红色 + 实线)
    ax.plot(t_foam, hfr_foam, label='Metal Foam', color='#d62728', linestyle='-', linewidth=2)

    # 3. 坐标轴与范围设置
    ax.set_ylim(0.8, 2.2)  # 参考图示的Y轴范围
    ax.set_xlim(0, time_max)

    # 4. 标签设置 (使用 LaTeX 格式输出 Omega 单位)
    ax.set_xlabel('Time / s', fontsize=14, fontweight='normal')
    # HFR 单位通常是 Ohm * cm^2
    ax.set_ylabel('HFR / $\Omega \cdot cm^{2}$', fontsize=14, fontweight='normal')

    # 5. 标注 (Annotate)
    # 由于曲线是从左上到右下，标注放在右上角区域比较合适

    # 金属泡沫标注
    ax.annotate('Metal Foam',
                xy=(100, hfr_foam[1000]),  # 指向 100s 处
                xytext=(110, 1.6),  # 文字位置
                arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.2),
                color='#d62728', fontsize=12, fontweight='bold')

    # 普通流道标注
    ax.annotate('Standard Flow Field',
                xy=(100, hfr_std[1000]),  # 指向 100s 处
                xytext=(60, 1.9),  # 文字位置
                arrowprops=dict(arrowstyle='->', color='#2ca02c', lw=1.2),
                color='#2ca02c', fontsize=12, fontweight='bold')

    # 6. 图例设置 (右上角，无边框)
    # HFR 曲线主要占据下方，右上角是空白
    ax.legend(loc='upper right', frameon=False, fontsize=12)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_hfr_curve()