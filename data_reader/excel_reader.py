# -*- coding: utf-8 -*-
"""
Excel文件读取模块

提供Excel文件读取功能，支持.xlsx和.xls格式。
"""

import pandas as pd
from typing import Optional, List, Union


def read_excel(file_path: str,
               sheet_name: Union[str, int] = 0,
               header: Optional[int] = 0,
               skip_rows: Optional[int] = None,
               use_cols: Optional[List[str]] = None,
               **kwargs) -> pd.DataFrame:
    """
    读取Excel文件
    
    Parameters
    ----------
    file_path : str
        文件路径
    sheet_name : str or int
        工作表名称或索引
    header : int, optional
        表头行号
    skip_rows : int, optional
        跳过的行数
    use_cols : list, optional
        使用的列名列表
    **kwargs
        传递给pd.read_excel的其他参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    """
    # 构建读取参数
    read_params = {
        'io': file_path,
        'sheet_name': sheet_name,
        'header': header,
    }
    
    if skip_rows is not None:
        read_params['skiprows'] = skip_rows
    
    if use_cols is not None:
        read_params['usecols'] = use_cols
    
    # 合并其他参数
    read_params.update(kwargs)
    
    # 读取数据
    df = pd.read_excel(**read_params)
    
    # 清理列名中的空白
    df.columns = [col.strip() if isinstance(col, str) else col for col in df.columns]
    
    return df


def get_sheet_names(file_path: str) -> List[str]:
    """
    获取Excel文件的工作表名称列表
    
    Parameters
    ----------
    file_path : str
        文件路径
    
    Returns
    -------
    list
        工作表名称列表
    """
    xl = pd.ExcelFile(file_path)
    return xl.sheet_names


def read_excel_all_sheets(file_path: str, **kwargs) -> dict:
    """
    读取Excel文件的所有工作表
    
    Parameters
    ----------
    file_path : str
        文件路径
    **kwargs
        传递给read_excel的参数
    
    Returns
    -------
    dict
        {sheet_name: DataFrame} 字典
    """
    sheet_names = get_sheet_names(file_path)
    result = {}
    
    for sheet_name in sheet_names:
        try:
            df = read_excel(file_path, sheet_name=sheet_name, **kwargs)
            result[sheet_name] = df
        except Exception as e:
            print(f"警告: 读取工作表 '{sheet_name}' 失败: {e}")
    
    return result


def read_excel_with_fallback(file_path: str, **kwargs) -> pd.DataFrame:
    """
    带回退机制的Excel读取
    
    如果标准读取失败，尝试多种配置组合。
    
    Parameters
    ----------
    file_path : str
        文件路径
    **kwargs
        传递给read_excel的参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    """
    # 尝试1: 标准读取
    try:
        return read_excel(file_path, **kwargs)
    except Exception:
        pass
    
    # 尝试2: 无表头
    try:
        return read_excel(file_path, header=None, **kwargs)
    except Exception:
        pass
    
    # 尝试3: 跳过第一行
    try:
        return read_excel(file_path, skip_rows=1, **kwargs)
    except Exception:
        pass
    
    # 尝试4: 尝试所有工作表
    try:
        sheets = read_excel_all_sheets(file_path, **kwargs)
        if sheets:
            # 返回第一个工作表
            return list(sheets.values())[0]
    except Exception:
        pass
    
    raise ValueError(f"无法读取文件 {file_path}，请检查文件格式")


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import os
    
    # 测试读取
    test_file = os.path.join(os.path.dirname(__file__), '..', 'PEMFC分析', 'test_data_narrow_rect.csv')
    
    # 转换为Excel测试（如果存在CSV）
    if os.path.exists(test_file):
        # 读取CSV并保存为Excel
        df_csv = pd.read_csv(test_file)
        excel_file = test_file.replace('.csv', '.xlsx')
        df_csv.to_excel(excel_file, index=False)
        
        # 测试Excel读取
        df = read_excel(excel_file)
        print(f"数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        print(f"\n前5行:")
        print(df.head())
        
        # 清理
        os.remove(excel_file)
    else:
        print(f"测试文件不存在: {test_file}")
