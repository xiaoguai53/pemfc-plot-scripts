# -*- coding: utf-8 -*-
"""
极化曲线绘图模块

提供PEMFC极化曲线的可视化功能。
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Optional, Tuple, Dict, List


def plot_polarization(current_density: np.ndarray,
                      voltage: np.ndarray,
                      ax: Optional[plt.Axes] = None,
                      label: str = None,
                      color: str = None,
                      show_power: bool = True,
                      show_markers: bool = True,
                      show_grid: bool = False,
                      figsize: Tuple[float, float] = (3.5, 2.8),
                      dpi: int = 300,
                      **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制单条极化曲线
    
    Parameters
    ----------
    current_density : array
        电流密度 (A/cm²)
    voltage : array
        电压 (V)
    ax : Axes, optional
        坐标轴对象
    label : str, optional
        曲线标签
    color : str, optional
        颜色
    show_power : bool
        是否显示功率密度曲线
    show_markers : bool
        是否显示数据点
    show_grid : bool
        是否显示网格
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 计算功率密度
    power = current_density * voltage
    
    # 创建图表
    if ax is None:
        fig, ax1 = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
        ax1 = ax
    
    ax2 = ax1.twinx() if show_power else None
    
    # 设置颜色
    if color is None:
        color = '#1f77b4'
    
    # 绘制电压曲线
    marker_kw = {'marker': 'o', 'markersize': 4, 'markerfacecolor': 'white',
                 'markeredgewidth': 0.8} if show_markers else {}
    
    ax1.plot(current_density, voltage,
             color=color, lw=1.0, linestyle='-',
             label=label or 'Voltage',
             **marker_kw)
    
    # 绘制功率曲线
    if show_power and ax2 is not None:
        ax2.plot(current_density, power,
                 color=color, lw=1.0, linestyle='--',
                 alpha=0.7,
                 label='Power' if label is None else f'{label} Power')
    
    # 设置坐标轴
    ax1.set_xlabel('Current density / A cm$^{-2}$')
    ax1.set_ylabel('Voltage / V')
    
    if show_power and ax2 is not None:
        ax2.set_ylabel('Power density / W cm$^{-2}$')
    
    # 设置范围
    ax1.set_xlim(0, current_density.max() * 1.05)
    ax1.set_ylim(0, voltage.max() * 1.1)
    
    if show_power and ax2 is not None:
        ax2.set_ylim(0, power.max() * 1.2)
    
    # 网格
    if show_grid:
        ax1.grid(True, alpha=0.3)
    
    # 图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    if show_power and ax2 is not None:
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='best', frameon=False)
    else:
        ax1.legend(loc='best', frameon=False)
    
    return fig, ax1


def plot_polarization_comparison(group_data: list,
                                 ax: Optional[plt.Axes] = None,
                                 colors: Optional[list] = None,
                                 show_power: bool = True,
                                 show_markers: bool = True,
                                 legend_loc: str = 'best',
                                 figsize: Tuple[float, float] = (5, 3.5),
                                 dpi: int = 300,
                                 **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制多组极化曲线对比
    
    Parameters
    ----------
    group_data : list
        [(current_density, voltage, label), ...] 列表
    ax : Axes, optional
        坐标轴对象
    colors : list, optional
        颜色列表
    show_power : bool
        是否显示功率密度曲线
    show_markers : bool
        是否显示数据点
    legend_loc : str
        图例位置
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 默认颜色 (Nature NPG)
    if colors is None:
        colors = ['#E64B35', '#3C5488', '#4DBBD5', '#00A087', '#F39B7F']
    
    # 创建图表
    if ax is None:
        fig, ax1 = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
        ax1 = ax
    
    ax2 = ax1.twinx() if show_power else None
    
    # 绘制每组数据
    for i, (j, v, label) in enumerate(group_data):
        color = colors[i % len(colors)]
        
        # 电压曲线
        marker_kw = {'marker': 'o', 'markersize': 4, 'markerfacecolor': 'white',
                     'markeredgewidth': 0.8} if show_markers else {}
        
        ax1.plot(j, v,
                 color=color, lw=1.0, linestyle='-',
                 label=label,
                 **marker_kw)
        
        # 功率曲线
        if show_power and ax2 is not None:
            power = j * v
            ax2.plot(j, power,
                     color=color, lw=1.0, linestyle='--',
                     alpha=0.7)
    
    # 设置坐标轴
    ax1.set_xlabel('Current density / A cm$^{-2}$')
    ax1.set_ylabel('Voltage / V')
    
    if show_power and ax2 is not None:
        ax2.set_ylabel('Power density / W cm$^{-2}$')
    
    # 设置范围
    max_j = max(item[0].max() for item in group_data)
    max_v = max(item[1].max() for item in group_data)
    max_p = max((item[0] * item[1]).max() for item in group_data)
    
    ax1.set_xlim(0, max_j * 1.05)
    ax1.set_ylim(0, max_v * 1.1)
    
    if show_power and ax2 is not None:
        ax2.set_ylim(0, max_p * 1.2)
    
    # 图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    if show_power and ax2 is not None:
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc=legend_loc, frameon=False)
    else:
        ax1.legend(loc=legend_loc, frameon=False)
    
    return fig, ax1


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')  # 非交互式后端
    
    print("=== Polarization Plot Module Test ===")
    
    # 测试数据
    j = np.array([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    v = np.array([0.95, 0.82, 0.75, 0.68, 0.60, 0.50, 0.35])
    
    # 测试单条曲线
    fig, ax = plot_polarization(j, v, label='Test')
    print(f"Figure size: {fig.get_size_inches()}")
    plt.close()
    
    # 测试对比
    v2 = v * 0.95
    group_data = [(j, v, 'Group 1'), (j, v2, 'Group 2')]
    fig, ax = plot_polarization_comparison(group_data)
    print(f"Comparison figure size: {fig.get_size_inches()}")
    plt.close()
    
    print("\nTest PASSED!")
