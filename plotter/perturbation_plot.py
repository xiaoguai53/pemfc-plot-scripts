# -*- coding: utf-8 -*-
"""
扰动图绘图模块

提供电压扰动信号的可视化功能。
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Optional, Tuple


def plot_perturbation(time: np.ndarray,
                      voltage: np.ndarray,
                      ax: Optional[plt.Axes] = None,
                      label: str = None,
                      color: str = None,
                      show_zoom: bool = True,
                      zoom_range: Optional[Tuple[float, float]] = None,
                      figsize: Tuple[float, float] = (6, 5),
                      dpi: int = 300,
                      **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制电压扰动图
    
    Parameters
    ----------
    time : array
        时间 (s)
    voltage : array
        电压 (V)
    ax : Axes, optional
        坐标轴对象
    label : str, optional
        曲线标签
    color : str, optional
        颜色
    show_zoom : bool
        是否显示局部放大图
    zoom_range : tuple, optional
        放大范围 (start, end)，None则自动选择
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, axes) 图表和坐标轴数组
    """
    # 创建图表
    if show_zoom:
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=figsize, dpi=dpi,
                                        gridspec_kw={'height_ratios': [2, 1]})
        axes = [ax1, ax2]
    else:
        fig, ax1 = plt.subplots(figsize=figsize, dpi=dpi)
        ax2 = None
        axes = [ax1]
    
    # 设置颜色
    if color is None:
        color = '#1f77b4'
    
    # 绘制整体曲线
    ax1.plot(time, voltage,
             color=color, linewidth=1,
             label=label or 'Voltage')
    
    # 设置坐标轴
    ax1.set_ylabel('Voltage / V')
    ax1.set_xlim(time.min(), time.max())
    
    # 局部放大
    if show_zoom and ax2 is not None:
        # 自动选择放大范围
        if zoom_range is None:
            # 选择中间1/4的区域
            t_center = (time.min() + time.max()) / 2
            t_span = (time.max() - time.min()) / 4
            zoom_range = (t_center - t_span / 2, t_center + t_span / 2)
        
        mask = (time >= zoom_range[0]) & (time <= zoom_range[1])
        t_zoom = time[mask]
        v_zoom = voltage[mask]
        
        ax2.plot(t_zoom, v_zoom,
                 color=color, linewidth=1.5)
        
        ax2.set_xlabel('Time / s')
        ax2.set_ylabel('Voltage / V')
        ax2.set_xlim(zoom_range)
    
    else:
        ax1.set_xlabel('Time / s')
    
    # 图例
    ax1.legend(loc='best', frameon=False)
    
    return fig, axes


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    
    print("=== Perturbation Plot Module Test ===")
    
    # 测试数据
    t = np.linspace(0, 200, 5000)
    freq = 0.5
    amplitude = 0.5
    
    # 生成方波信号
    base_wave = amplitude * np.sign(np.sin(2 * np.pi * freq * t))
    window_size = 60
    base_wave = np.convolve(base_wave, np.ones(window_size) / window_size, mode='same')
    
    # 添加噪声
    np.random.seed(42)
    noise = np.random.normal(0, 0.015, len(t))
    voltage = base_wave + noise
    
    # 测试绘图
    fig, axes = plot_perturbation(t, voltage, label='Perturbation')
    print(f"Figure size: {fig.get_size_inches()}")
    plt.close()
    
    print("\nTest PASSED!")
