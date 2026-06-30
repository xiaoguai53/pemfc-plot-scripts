# -*- coding: utf-8 -*-
"""
PEMFC_plots 数据处理模块

提供PEMFC数据的计算、拟合和分析功能。

用法：
    from data_processor import polarization, impedance, temperature
    
    # 极化曲线处理
    result = polarization.calculate_power(current_density, voltage)
    
    # 阻抗数据处理
    xc, yc, R = impedance.fit_circle(zreal, zimag)
    
    # 温升曲线生成
    t, T = temperature.generate_temperature_curve(-15, 0, 150)
"""

from . import polarization
from . import impedance
from . import temperature
from . import fitting

__all__ = [
    'polarization',
    'impedance',
    'temperature',
    'fitting',
]

__version__ = '1.0.0'
