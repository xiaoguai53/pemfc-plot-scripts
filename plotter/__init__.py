# -*- coding: utf-8 -*-
"""
PEMFC_plots 绘图模块

提供统一的PEMFC数据可视化接口。

用法：
    from plotter import plot_polarization, plot_eis, plot_temperature
    
    # 绘制极化曲线
    fig, ax = plot_polarization(current_density, voltage)
    
    # 绘制阻抗谱
    fig, ax = plot_eis(zreal, zimag)
    
    # 绘制温升曲线
    fig, ax = plot_temperature(time, temperature)
"""

from .publication import Curve, plot_single, save_single, stack_metrics
from .polarization_plot import plot_polarization, plot_polarization_comparison
from .eis_plot import plot_eis, plot_eis_comparison
from .temperature_plot import plot_temperature, plot_hfr
from .perturbation_plot import plot_perturbation

__all__ = [
    'Curve', 'plot_single', 'save_single', 'stack_metrics',
    'plot_polarization',
    'plot_polarization_comparison',
    'plot_eis',
    'plot_eis_comparison',
    'plot_temperature',
    'plot_hfr',
    'plot_perturbation',
]

__version__ = '3.0.0'
