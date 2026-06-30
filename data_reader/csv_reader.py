# -*- coding: utf-8 -*-
"""
CSV文件读取模块

提供CSV文件读取功能，支持自动编码检测和多种分隔符。
"""

import pandas as pd
from typing import Optional, List


def detect_encoding(file_path: str, sample_size: int = 10000) -> str:
    """
    检测文件编码
    
    Parameters
    ----------
    file_path : str
        文件路径
    sample_size : int
        采样大小（字节）
    
    Returns
    -------
    str
        检测到的编码
    """
    encodings_to_try = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'gb18030', 'latin1']
    
    for encoding in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                f.read(sample_size)
            return encoding
        except (UnicodeDecodeError, UnicodeError):
            continue
    
    # 默认返回utf-8
    return 'utf-8'


def detect_delimiter(file_path: str, encoding: str = 'utf-8', sample_lines: int = 5) -> str:
    """
    检测CSV分隔符
    
    Parameters
    ----------
    file_path : str
        文件路径
    encoding : str
        文件编码
    sample_lines : int
        采样行数
    
    Returns
    -------
    str
        分隔符字符
    """
    delimiters = [',', '\t', ';', '|']
    
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            lines = [f.readline() for _ in range(sample_lines)]
    except Exception:
        return ','
    
    # 统计每个分隔符在各行中出现的次数
    delimiter_scores = {}
    for delim in delimiters:
        counts = [line.count(delim) for line in lines]
        if counts and all(c > 0 for c in counts):
            # 检查是否一致
            if len(set(counts)) == 1:
                delimiter_scores[delim] = counts[0]
    
    if delimiter_scores:
        # 返回出现次数最多的分隔符
        return max(delimiter_scores, key=delimiter_scores.get)
    
    return ','


def read_csv(file_path: str,
             encoding: Optional[str] = None,
             delimiter: Optional[str] = None,
             header: Optional[int] = 0,
             skip_rows: Optional[int] = None,
             use_cols: Optional[List[str]] = None,
             **kwargs) -> pd.DataFrame:
    """
    读取CSV文件
    
    Parameters
    ----------
    file_path : str
        文件路径
    encoding : str, optional
        文件编码，None则自动检测
    delimiter : str, optional
        分隔符，None则自动检测
    header : int, optional
        表头行号
    skip_rows : int, optional
        跳过的行数
    use_cols : list, optional
        使用的列名列表
    **kwargs
        传递给pd.read_csv的其他参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    """
    # 自动检测编码
    if encoding is None:
        encoding = detect_encoding(file_path)
    
    # 自动检测分隔符
    if delimiter is None:
        delimiter = detect_delimiter(file_path, encoding)
    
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
        for enc in ['gbk', 'gb2312', 'gb18030']:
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
    
    return df


def read_csv_with_fallback(file_path: str, **kwargs) -> pd.DataFrame:
    """
    带回退机制的CSV读取
    
    如果标准读取失败，尝试多种配置组合。
    
    Parameters
    ----------
    file_path : str
        文件路径
    **kwargs
        传递给read_csv的参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    """
    # 尝试1: 标准读取
    try:
        return read_csv(file_path, **kwargs)
    except Exception:
        pass
    
    # 尝试2: 无表头
    try:
        return read_csv(file_path, header=None, **kwargs)
    except Exception:
        pass
    
    # 尝试3: 跳过第一行
    try:
        return read_csv(file_path, skip_rows=1, **kwargs)
    except Exception:
        pass
    
    # 尝试4: 尝试不同编码
    for encoding in ['utf-8', 'gbk', 'latin1']:
        try:
            return read_csv(file_path, encoding=encoding, **kwargs)
        except Exception:
            continue
    
    raise ValueError(f"无法读取文件 {file_path}，请检查文件格式")


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import os
    
    # 测试编码检测
    test_file = os.path.join(os.path.dirname(__file__), '..', 'PEMFC分析', 'test_data_narrow_rect.csv')
    if os.path.exists(test_file):
        encoding = detect_encoding(test_file)
        print(f"检测到编码: {encoding}")
        
        delimiter = detect_delimiter(test_file, encoding)
        print(f"检测到分隔符: {repr(delimiter)}")
        
        df = read_csv(test_file)
        print(f"\n数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        print(f"\n前5行:")
        print(df.head())
    else:
        print(f"测试文件不存在: {test_file}")
