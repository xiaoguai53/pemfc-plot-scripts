# -*- coding: utf-8 -*-
"""
温度曲线绘图模块

提供PEMFC温度相关数据的可视化功能。
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Optional, Tuple, List


def plot_temperature(time: np.ndarray,
                     temperature: np.ndarray,
                     ax: Optional[plt.Axes] = None,
                     label: str = None,
                     color: str = None,
                     linestyle: str = '-',
                     show_ambient: bool = False,
                     ambient_temp: float = -15,
                     show_annotation: bool = True,
                     figsize: Tuple[float, float] = (6, 4),
                     dpi: int = 300,
                     **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制温度曲线
    
    Parameters
    ----------
    time : array
        时间 (s)
    temperature : array
        温度 (°C)
    ax : Axes, optional
        坐标轴对象
    label : str, optional
        曲线标签
    color : str, optional
        颜色
    linestyle : str
        线型
    show_ambient : bool
        是否显示环境温度线
    ambient_temp : float
        环境温度
    show_annotation : bool
        是否显示标注
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 创建图表
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
    
    # 设置颜色
    if color is None:
        color = '#d62728'
    
    # 绘制温度曲线
    ax.plot(time, temperature,
            color=color, linewidth=2, linestyle=linestyle,
            label=label or 'Temperature')
    
    # 绘制环境温度
    if show_ambient:
        ax.axhline(y=ambient_temp, color='#1f77b4', linestyle='--',
                    linewidth=1.5, label='Ambient')
    
    # 标注终点
    if show_annotation and len(time) > 0 and len(temperature) > 0:
        final_time = time[-1]
        final_temp = temperature[-1]
        
        ax.annotate(f'{final_time:.0f} s',
                    xy=(final_time, final_temp),
                    xytext=(final_time + 5, final_temp + 1),
                    arrowprops=dict(arrowstyle='->', color=color),
                    fontsize=10, color=color)
    
    # 设置坐标轴
    ax.set_xlabel('Time / s')
    ax.set_ylabel('Temperature / $^{\\circ}$C')
    
    # 图例
    ax.legend(loc='best', frameon=False)
    
    return fig, ax


def plot_hfr(time: np.ndarray,
             hfr: np.ndarray,
             ax: Optional[plt.Axes] = None,
             label: str = None,
             color: str = None,
             linestyle: str = '-',
             show_fit: bool = False,
             fit_params: Optional[dict] = None,
             figsize: Tuple[float, float] = (6, 4),
             dpi: int = 300,
             **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制HFR衰减曲线
    
    Parameters
    ----------
    time : array
        时间 (s)
    hfr : array
        高频电阻 (Ω·cm²)
    ax : Axes, optional
        坐标轴对象
    label : str, optional
        曲线标签
    color : str, optional
        颜色
    linestyle : str
        线型
    show_fit : bool
        是否显示拟合曲线
    fit_params : dict, optional
        拟合参数
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 创建图表
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
    
    # 设置颜色
    if color is None:
        color = '#2ca02c'
    
    # 绘制HFR曲线
    ax.plot(time, hfr,
            color=color, linewidth=2, linestyle=linestyle,
            label=label or 'HFR')
    
    # 绘制拟合曲线
    if show_fit and fit_params is not None:
        end_val = fit_params.get('end_val', hfr[-1])
        start_val = fit_params.get('start_val', hfr[0])
        decay_rate = fit_params.get('decay_rate', 0.01)
        
        t_fit = np.linspace(0, time.max(), 200)
        hfr_fit = end_val + (start_val - end_val) * np.exp(-decay_rate * t_fit)
        
        ax.plot(t_fit, hfr_fit,
                '--', color=color, linewidth=1.5,
                alpha=0.7, label='Fit')
    
    # 设置坐标轴
    ax.set_xlabel('Time / s')
    ax.set_ylabel('HFR / $\\Omega \\cdot cm^{2}$')
    
    # 图例
    ax.legend(loc='best', frameon=False)
    
    return fig, ax


def plot_temperature_comparison(group_data: list,
                                ax: Optional[plt.Axes] = None,
                                colors: Optional[list] = None,
                                linestyles: Optional[list] = None,
                                show_ambient: bool = True,
                                ambient_temp: float = -15,
                                figsize: Tuple[float, float] = (6, 4),
                                dpi: int = 300,
                                **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制多组温度曲线对比
    
    Parameters
    ----------
    group_data : list
        [(time, temperature, label), ...] 列表
    ax : Axes, optional
        坐标轴对象
    colors : list, optional
        颜色列表
    linestyles : list, optional
        线型列表
    show_ambient : bool
        是否显示环境温度
    ambient_temp : float
        环境温度
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 默认颜色
    if colors is None:
        colors = ['#d62728', '#2ca02c', '#1f77b4', '#9467bd', '#8c564b']
    
    # 默认线型
    if linestyles is None:
        linestyles = ['-', '-.', '--', ':', '-']
    
    # 创建图表
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
    
    # 绘制环境温度
    if show_ambient:
        max_time = max(item[0].max() for item in group_data)
        ax.axhline(y=ambient_temp, color='#1f77b4', linestyle='--',
                    linewidth=1.5, label='Ambient')
    
    # 绘制每组数据
    for i, (t, T, label) in enumerate(group_data):
        color = colors[i % len(colors)]
        linestyle = linestyles[i % len(linestyles)]
        
        ax.plot(t, T,
                color=color, linewidth=2, linestyle=linestyle,
                label=label)
    
    # 设置坐标轴
    ax.set_xlabel('Time / s')
    ax.set_ylabel('Temperature / $^{\\circ}$C')
    
    # 图例
    ax.legend(loc='best', frameon=False)
    
    return fig, ax


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    
    print("=== Temperature Plot Module Test ===")
    
    # 测试数据
    t = np.linspace(0, 150, 200)
    T = -15 + 15 * (1 - np.exp(-t / 30))
    
    # 测试单条曲线
    fig, ax = plot_temperature(t, T, label='Metal Foam')
    print(f"Figure size: {fig.get_size_inches()}")
    plt.close()
    
    # 测试HFR
    hfr = 1.85 - 0.7 * (1 - np.exp(-0.015 * t))
    fig, ax = plot_hfr(t, hfr, label='HFR')
    print(f"HFR figure size: {fig.get_size_inches()}")
    plt.close()
    
    print("\nTest PASSED!")
