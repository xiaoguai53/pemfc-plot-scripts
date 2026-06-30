# -*- coding: utf-8 -*-
"""
电化学阻抗谱(EIS)绘图模块

提供EIS Nyquist图的可视化功能。
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Optional, Tuple, List


def plot_eis(zreal: np.ndarray,
             zimag: np.ndarray,
             ax: Optional[plt.Axes] = None,
             label: str = None,
             color: str = None,
             show_fit: bool = True,
             fit_result: Optional[dict] = None,
             scale_factor: float = 1.0,
             figsize: Tuple[float, float] = (4, 3),
             dpi: int = 300,
             **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制EIS Nyquist图
    
    Parameters
    ----------
    zreal : array
        实部数据 (Zreal)
    zimag : array
        虚部数据 (-Zimag)
    ax : Axes, optional
        坐标轴对象
    label : str, optional
        数据标签
    color : str, optional
        颜色
    show_fit : bool
        是否显示拟合曲线
    fit_result : dict, optional
        拟合结果（包含 x_fit, y_fit）
    scale_factor : float
        缩放因子
    figsize : tuple
        图表尺寸
    dpi : int
        分辨率
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    # 缩放数据
    zreal_scaled = zreal * scale_factor
    zimag_scaled = zimag * scale_factor
    
    # 创建图表
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
    
    # 设置颜色
    if color is None:
        color = '#1f77b4'
    
    # 绘制数据点
    ax.plot(zreal_scaled, zimag_scaled,
            marker='o', linestyle='', color=color,
            markersize=4, alpha=0.6,
            label=label or 'Experimental')
    
    # 绘制拟合曲线
    if show_fit and fit_result is not None:
        x_fit = fit_result.get('x_fit', np.array([]))
        y_fit = fit_result.get('y_fit', np.array([]))
        
        if len(x_fit) > 0 and len(y_fit) > 0:
            ax.plot(x_fit * scale_factor, y_fit * scale_factor,
                    '-', color=color, linewidth=2,
                    label='Fit')
    
    # 设置坐标轴
    ax.set_xlabel(r'$Z_{Re}$ / $\Omega \cdot cm^{2}$')
    ax.set_ylabel(r'$-Z_{Im}$ / $\Omega \cdot cm^{2}$')
    
    # 设置比例
    ax.set_aspect('equal', adjustable='box')
    
    # 图例
    ax.legend(loc='best', frameon=False)
    
    return fig, ax


def plot_eis_comparison(group_data: list,
                        ax: Optional[plt.Axes] = None,
                        colors: Optional[list] = None,
                        markers: Optional[list] = None,
                        scale_factor: float = 1.0,
                        figsize: Tuple[float, float] = (5, 4),
                        dpi: int = 300,
                        **kwargs) -> Tuple[plt.Figure, plt.Axes]:
    """
    绘制多组EIS数据对比
    
    Parameters
    ----------
    group_data : list
        [(zreal, zimag, label), ...] 列表
    ax : Axes, optional
        坐标轴对象
    colors : list, optional
        颜色列表
    markers : list, optional
        标记样式列表
    scale_factor : float
        缩放因子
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
    
    # 默认标记
    if markers is None:
        markers = ['o', '^', 's', 'D', 'v']
    
    # 创建图表
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    else:
        fig = ax.get_figure()
    
    # 绘制每组数据
    for i, (zr, zi, label) in enumerate(group_data):
        color = colors[i % len(colors)]
        marker = markers[i % len(markers)]
        
        ax.plot(zr * scale_factor, zi * scale_factor,
                marker=marker, linestyle='', color=color,
                markersize=5, alpha=0.6,
                label=label)
    
    # 设置坐标轴
    ax.set_xlabel(r'$Z_{Re}$ / $\Omega \cdot cm^{2}$')
    ax.set_ylabel(r'$-Z_{Im}$ / $\Omega \cdot cm^{2}$')
    
    # 设置比例
    ax.set_aspect('equal', adjustable='box')
    
    # 图例
    ax.legend(loc='best', frameon=False)
    
    return fig, ax


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    
    print("=== EIS Plot Module Test ===")
    
    # 测试数据（半圆）
    theta = np.linspace(0, np.pi, 50)
    zreal = 0.01 + 0.005 * np.cos(theta)
    zimag = 0.005 + 0.005 * np.sin(theta)
    
    # 测试单条曲线
    fig, ax = plot_eis(zreal, zimag, label='Test', scale_factor=25)
    print(f"Figure size: {fig.get_size_inches()}")
    plt.close()
    
    # 测试对比
    zreal2 = 0.012 + 0.006 * np.cos(theta)
    zimag2 = 0.006 + 0.006 * np.sin(theta)
    group_data = [(zreal, zimag, 'Group 1'), (zreal2, zimag2, 'Group 2')]
    fig, ax = plot_eis_comparison(group_data, scale_factor=25)
    print(f"Comparison figure size: {fig.get_size_inches()}")
    plt.close()
    
    print("\nTest PASSED!")
