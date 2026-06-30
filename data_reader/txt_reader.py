# -*- coding: utf-8 -*-
"""
TXT文件读取模块

提供纯文本数据文件读取功能，支持多种格式。
"""

import pandas as pd
import numpy as np
from typing import Optional, List, Tuple
import re


def detect_txt_format(file_path: str, sample_lines: int = 20) -> str:
    """
    检测TXT文件格式
    
    Parameters
    ----------
    file_path : str
        文件路径
    sample_lines : int
        采样行数
    
    Returns
    -------
    str
        文件格式: 'csv', 'space_separated', 'tab_separated', 'custom'
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = [f.readline() for _ in range(sample_lines)]
    except UnicodeDecodeError:
        with open(file_path, 'r', encoding='gbk') as f:
            lines = [f.readline() for _ in range(sample_lines)]
    
    # 过滤空行
    lines = [line.strip() for line in lines if line.strip()]
    
    if not lines:
        return 'unknown'
    
    # 检测分隔符
    first_line = lines[0]
    
    if ',' in first_line:
        return 'csv'
    elif '\t' in first_line:
        return 'tab_separated'
    elif '  ' in first_line:  # 多个空格
        return 'space_separated'
    else:
        return 'custom'


def read_txt(file_path: str,
             delimiter: Optional[str] = None,
             header: Optional[int] = 0,
             skip_rows: Optional[int] = None,
             use_cols: Optional[List[str]] = None,
             encoding: Optional[str] = None,
             **kwargs) -> pd.DataFrame:
    """
    读取TXT数据文件
    
    支持多种分隔符和格式。
    
    Parameters
    ----------
    file_path : str
        文件路径
    delimiter : str, optional
        分隔符，None则自动检测
    header : int, optional
        表头行号
    skip_rows : int, optional
        跳过的行数
    use_cols : list, optional
        使用的列名列表
    encoding : str, optional
        文件编码，None则自动检测
    **kwargs
        传递给pd.read_csv的其他参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    """
    # 检测编码
    if encoding is None:
        from .csv_reader import detect_encoding
        encoding = detect_encoding(file_path)
    
    # 检测格式
    txt_format = detect_txt_format(file_path)
    
    # 根据格式设置分隔符
    if delimiter is None:
        if txt_format == 'csv':
            delimiter = ','
        elif txt_format == 'tab_separated':
            delimiter = '\t'
        elif txt_format == 'space_separated':
            delimiter = r'\s+'  # 正则表达式匹配多个空格
        else:
            delimiter = r'\s+'
    
    # 构建读取参数
    read_params = {
        'filepath_or_buffer': file_path,
        'encoding': encoding,
        'sep': delimiter,
        'header': header,
    }
    
    if skip_rows is not None:
        read_params['skiprows'] = skip_rows
    
    if use_cols is not None:
        read_params['usecols'] = use_cols
    
    # 合并其他参数
    read_params.update(kwargs)
    
    # 读取数据
    try:
        df = pd.read_csv(**read_params)
    except UnicodeDecodeError:
        # 尝试其他编码
        for enc in ['gbk', 'gb2312', 'latin1']:
            try:
                read_params['encoding'] = enc
                df = pd.read_csv(**read_params)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ValueError(f"无法解码文件 {file_path}")
    
    # 清理列名中的空白
    df.columns = [col.strip() if isinstance(col, str) else col for col in df.columns]
    
    # 移除全NaN的行
    df = df.dropna(how='all')
    
    return df


def read_eis_data(file_path: str, **kwargs) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    读取EIS（电化学阻抗谱）数据
    
    假设数据包含实部和虚部两列。
    
    Parameters
    ----------
    file_path : str
        文件路径
    **kwargs
        传递给read_txt的参数
    
    Returns
    -------
    tuple
        (real_part, imag_part) 实部和虚部数据
    """
    df = read_txt(file_path, **kwargs)
    
    # 查找阻抗相关列
    zreal_col = None
    zimag_col = None
    
    for col in df.columns:
        col_lower = str(col).lower()
        if 'zreal' in col_lower or 'z_real' in col_lower or 'real' in col_lower:
            zreal_col = col
        elif 'zimag' in col_lower or 'z_imag' in col_lower or 'imag' in col_lower or 'neg' in col_lower:
            zimag_col = col
    
    if zreal_col is None or zimag_col is None:
        # 假设前两列是实部和虚部
        if len(df.columns) >= 2:
            zreal_col = df.columns[0]
            zimag_col = df.columns[1]
        else:
            raise ValueError("无法识别阻抗数据列")
    
    return df[zreal_col], df[zimag_col]


def read_polarization_data(file_path: str, **kwargs) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    读取极化曲线数据
    
    假设数据包含电流密度和电压两列。
    
    Parameters
    ----------
    file_path : str
        文件路径
    **kwargs
        传递给read_txt的参数
    
    Returns
    -------
    tuple
        (current_density, voltage) 电流密度和电压数据
    """
    from .base import standardize_columns
    
    df = read_txt(file_path, **kwargs)
    df = standardize_columns(df)
    
    if 'Current Density' not in df.columns or 'Voltage' not in df.columns:
        raise ValueError("无法识别极化曲线数据列")
    
    return df['Current Density'], df['Voltage']


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import os
    
    # 测试读取
    test_file = os.path.join(os.path.dirname(__file__), '..', 'PEMFC分析', 'test_data_narrow_rect.csv')
    
    if os.path.exists(test_file):
        # 检测格式
        txt_format = detect_txt_format(test_file)
        print(f"检测到格式: {txt_format}")
        
        # 读取数据
        df = read_txt(test_file)
        print(f"\n数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        print(f"\n前5行:")
        print(df.head())
    else:
        print(f"测试文件不存在: {test_file}")
