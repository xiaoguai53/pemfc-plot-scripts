# -*- coding: utf-8 -*-
"""
PEMFC_plots 数据读取模块

提供统一的CSV/Excel/TXT数据读取接口。

用法：
    from data_reader import read_data, read_csv, read_excel
    
    # 自动检测格式
    df = read_data('data.csv')
    
    # 指定格式
    df = read_csv('data.csv')
    df = read_excel('data.xlsx')
"""

from .csv_reader import read_csv, detect_encoding
from .excel_reader import read_excel
from .txt_reader import read_txt
from .base import read_data, standardize_columns, validate_data

__all__ = [
    'read_data',
    'read_csv',
    'read_excel',
    'read_txt',
    'detect_encoding',
    'standardize_columns',
    'validate_data',
]

__version__ = '1.0.0'
