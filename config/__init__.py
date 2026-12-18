# -*- coding: utf-8 -*-
"""
PEMFC_plots 配置模块

提供统一的matplotlib样式管理和全局配置。

用法：
    from config import apply_style, get_color, create_figure
    
    # 应用Nature风格
    apply_style('nature')
    
    # 获取颜色
    color = get_color(0, 'npg')
    
    # 创建图表
    fig, ax = create_figure('nature', 'single_column')
"""

from .global_style import (
    # 核心函数
    apply_style,
    get_preset,
    get_colors,
    get_color,
    get_figure_size,
    create_figure,
    
    # 辅助函数
    apply_axes_style,
    save_figure,
    
    # 颜色常量
    NPG_COLORS,
    SCIENCE_COLORS,
    CUSTOM_COLORS,
    GONG2024_COLORS,
    
    # 尺寸常量
    FIGURE_SIZES,
    DPI_PRESETS,
)

__all__ = [
    'apply_style',
    'get_preset',
    'get_colors',
    'get_color',
    'get_figure_size',
    'create_figure',
    'apply_axes_style',
    'save_figure',
    'NPG_COLORS',
    'SCIENCE_COLORS',
    'CUSTOM_COLORS',
    'GONG2024_COLORS',
    'FIGURE_SIZES',
    'DPI_PRESETS',
]

__version__ = '3.0.0'
__author__ = 'PEMFC_plots'
