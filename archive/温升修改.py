import matplotlib.pyplot as plt
import numpy as np

# 1. 全局绘图风格设置 (新罗马字体 + 科研风格)
config = {
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 12,
    "axes.linewidth": 1.2,  # 边框粗细
    "xtick.direction": "in",  # X轴刻度朝内
    "ytick.direction": "in",  # Y轴刻度朝内
    "xtick.top": True,  # 开启顶部刻度
    "ytick.right": True,  # 开启右侧刻度
    "xtick.major.size": 4,  # 主刻度长度
    "ytick.major.size": 4,
}
plt.rcParams.update(config)


def generate_fluctuating_curve(start_temp, target_temp, target_time, time_step=0.1):
    """
    生成带波动的非线性温升曲线 (逻辑保持不变)
    """
    t = np.arange(0, target_time * 1.2, time_step)

    # 模拟前20s的陡峭温升
    jump_amplitude = 4.0
    tau = 6.0
    T_initial_jump = jump_amplitude * (1 - np.exp(-t / tau))

    # 模拟线性温升
    remaining_temp_rise = (target_temp - start_temp) - jump_amplitude
    slope = remaining_temp_rise / target_time
    T_linear = slope * t

    # 添加波动噪声
    np.random.seed(int(target_time))
    noise = np.random.normal(0, 0.1, size=len(t))

    # 合成
    T = start_temp + T_initial_jump + T_linear + noise

    # 平滑处理
    window_size = 8
    T_smooth = np.convolve(T, np.ones(window_size) / window_size, mode='same')
    T_smooth[0:window_size] = T[0:window_size]

    # 截断数据 (Cutoff at 0°C)
    valid_indices = np.where(T_smooth <= 0)[0]

    if len(valid_indices) > 0:
        cutoff_idx = valid_indices[-1]
        t_final = t[:cutoff_idx + 1]
        T_final = T_smooth[:cutoff_idx + 1]

        # 强制终点归零修正
        if T_final[-1] < -0.05:
            t_final = np.append(t_final, t[cutoff_idx + 1])
            T_final = np.append(T_final, 0)
        else:
            T_final[-1] = 0
        return t_final, T_final

    return t, T_smooth


def plot_cold_start_optimized_layout():
    # 设定参数
    T_start = -15
    T_end = 0
    time_std = 150  # 普通流道
    time_foam = 105  # 金属泡沫

    # 生成数据
    t_std, y_std = generate_fluctuating_curve(T_start, T_end, time_std)
    t_foam, y_foam = generate_fluctuating_curve(T_start, T_end, time_foam)

    # 创建画布
    fig, ax = plt.subplots(figsize=(8, 6))

    # 1. 绘制环境温度 (蓝色 + 虚线) - 修改下标为正体 \mathrm{amb}
    max_time = max(t_std[-1], t_foam[-1]) * 1.05
    ax.hlines(-15, 0, max_time, colors='#1f77b4', linestyles='--', label=r'Ambient Temp ($T_{\mathrm{amb}}$)',
              linewidth=2)

    # 2. 绘制普通流道 (绿色 + 点划线) - 修改下标为正体 \mathrm{cell}
    ax.plot(t_std, y_std, label=r'Standard Flow Field ($T_{\mathrm{cell}}$)', color='#2ca02c', linestyle='-.',
            linewidth=2)

    # 3. 绘制金属泡沫 (红色 + 实线) - 修改下标为正体 \mathrm{cell}
    ax.plot(t_foam, y_foam, label=r'Metal Foam ($T_{\mathrm{cell}}$)', color='#d62728', linestyle='-', linewidth=2)

    # 4. 辅助线 (0度线)
    ax.axhline(y=0, color='black', linestyle=':', linewidth=1, alpha=0.6)

    # 5. 坐标轴与范围设置
    ax.set_ylim(-16, 0)
    ax.set_xlim(0, max_time)

    # 6. 标签 (Time / s 格式)
    ax.set_xlabel('Time / s', fontsize=14, fontweight='normal')
    ax.set_ylabel('Temperature / $^{\circ}$C', fontsize=14, fontweight='normal')

    # ==========================================
    # 7. 标注时间点 (已修改位置避开曲线)
    # ==========================================

    # 红色曲线标注：文字放在右下方，位于两根曲线中间的空白区
    ax.annotate(f'{int(t_foam[-1])} s',
                xy=(t_foam[-1], 0),
                xytext=(t_foam[-1] + 8, -1.5),  # 向右下偏移
                arrowprops=dict(arrowstyle='->', color='#d62728', lw=1.2),
                color='#d62728', fontsize=12, fontweight='bold', ha='left')  # 改为左对齐

    # 绿色曲线标注：文字放在左下方，处于绿线下方空隙
    ax.annotate(f'{int(t_std[-1])} s',
                xy=(t_std[-1], 0),
                xytext=(t_std[-1] - 8, -2.5),  # 向左下偏移
                arrowprops=dict(arrowstyle='->', color='#2ca02c', lw=1.2),
                color='#2ca02c', fontsize=12, fontweight='bold', ha='right')  # 改为右对齐

    # 8. 图例设置 (左上角 + 去除边框)
    ax.legend(loc='upper left', frameon=False, fontsize=12)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_cold_start_optimized_layout()