# -*- coding: utf-8 -*-
"""
PEMFC_plots 导出模块

提供图片和数据的多格式导出功能。

用法：
    from exporter import save_figure, export_data
    
    # 保存图表
    save_figure(fig, 'output/plot', formats=['png', 'pdf'])
    
    # 导出数据
    export_data(df, 'output/data', formats=['csv', 'excel'])
"""

from .image_export import save_figure, save_figure_batch
from .data_export import export_data, export_analysis_results

__all__ = [
    'save_figure',
    'save_figure_batch',
    'export_data',
    'export_analysis_results',
]

__version__ = '1.0.0'
