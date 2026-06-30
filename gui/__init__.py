# -*- coding: utf-8 -*-
"""
PEMFC_plots GUI模块

提供基于tkinter的图形化分析界面。

用法：
    from gui import FuelCellAnalyzer
    
    # 或直接运行
    python gui/analyzer_gui.py
"""

from .analyzer_gui import FuelCellAnalyzer, main

__all__ = [
    'FuelCellAnalyzer',
    'main',
]

__version__ = '2.0.0'
