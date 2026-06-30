# -*- coding: utf-8 -*-
"""
数据导出模块

提供数据的多格式导出功能。
"""

import os
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any


def export_data(df: pd.DataFrame,
                filename: str,
                formats: Optional[List[str]] = None,
                index: bool = False,
                **kwargs) -> List[str]:
    """
    导出DataFrame到文件
    
    Parameters
    ----------
    df : DataFrame
        数据
    filename : str
        文件名（不含扩展名）
    formats : list, optional
        输出格式列表，默认 ['csv']
    index : bool
        是否包含索引列
    **kwargs
        传递给导出函数的参数
    
    Returns
    -------
    list
        保存的文件路径列表
    """
    if formats is None:
        formats = ['csv']
    
    saved_files = []
    
    for fmt in formats:
        if fmt == 'csv':
            output_path = f"{filename}.csv"
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            df.to_csv(output_path, index=index, encoding='utf-8-sig', **kwargs)
            
        elif fmt in ['excel', 'xlsx']:
            output_path = f"{filename}.xlsx"
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            df.to_excel(output_path, index=index, engine='openpyxl', **kwargs)
            
        elif fmt == 'tsv':
            output_path = f"{filename}.tsv"
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            df.to_csv(output_path, index=index, sep='\t', **kwargs)
            
        else:
            raise ValueError(f"不支持的格式: {fmt}")
        
        saved_files.append(output_path)
    
    return saved_files


def export_arrays(arrays: Dict[str, np.ndarray],
                  filename: str,
                  formats: Optional[List[str]] = None,
                  **kwargs) -> List[str]:
    """
    导出多个数组到文件
    
    Parameters
    ----------
    arrays : dict
        {name: array} 字典
    filename : str
        文件名
    formats : list, optional
        输出格式列表
    
    Returns
    -------
    list
        保存的文件路径列表
    """
    # 转换为DataFrame
    df = pd.DataFrame(arrays)
    
    return export_data(df, filename, formats=formats, **kwargs)


def export_analysis_results(results: Dict[str, Any],
                           filename: str,
                           formats: Optional[List[str]] = None,
                           **kwargs) -> List[str]:
    """
    导出分析结果
    
    Parameters
    ----------
    results : dict
        分析结果字典
    filename : str
        文件名
    formats : list, optional
        输出格式列表
    
    Returns
    -------
    list
        保存的文件路径列表
    """
    # 将结果转换为可序列化的格式
    exportable = {}
    
    for key, value in results.items():
        if isinstance(value, np.ndarray):
            exportable[key] = value
        elif isinstance(value, (int, float, str, bool)):
            exportable[key] = value
        elif isinstance(value, dict):
            # 递归处理嵌套字典
            for sub_key, sub_value in value.items():
                if isinstance(sub_value, np.ndarray):
                    exportable[f"{key}_{sub_key}"] = sub_value
                elif isinstance(sub_value, (int, float)):
                    exportable[f"{key}_{sub_key}"] = sub_value
    
    df = pd.DataFrame(exportable)
    
    return export_data(df, filename, formats=formats, **kwargs)


def export_to_json(df: pd.DataFrame,
                   filename: str,
                   orient: str = 'records',
                   **kwargs) -> str:
    """
    导出为JSON格式
    
    Parameters
    ----------
    df : DataFrame
        数据
    filename : str
        文件名
    orient : str
        JSON方向
    
    Returns
    -------
    str
        保存的文件路径
    """
    output_path = f"{filename}.json"
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    df.to_json(output_path, orient=orient, force_ascii=False, **kwargs)
    
    return output_path


def export_multi_sheet(excel_data: Dict[str, pd.DataFrame],
                      filename: str,
                      **kwargs) -> str:
    """
    导出多个工作表到Excel文件
    
    Parameters
    ----------
    excel_data : dict
        {sheet_name: DataFrame} 字典
    filename : str
        文件名
    
    Returns
    -------
    str
        保存的文件路径
    """
    output_path = f"{filename}.xlsx"
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for sheet_name, df in excel_data.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False, **kwargs)
    
    return output_path


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import tempfile
    
    print("=== Data Export Module Test ===")
    
    # 创建测试数据
    df = pd.DataFrame({
        'current_density': [0, 0.5, 1.0, 1.5, 2.0],
        'voltage': [0.95, 0.82, 0.75, 0.68, 0.60],
        'power': [0, 0.41, 0.75, 1.02, 1.20],
    })
    
    print(f"Test data:\n{df}")
    
    # 测试导出
    with tempfile.TemporaryDirectory() as tmpdir:
        filename = os.path.join(tmpdir, 'test_data')
        
        saved = export_data(df, filename, formats=['csv', 'excel'])
        print(f"\nSaved files: {saved}")
        
        # 检查文件
        for f in saved:
            if os.path.exists(f):
                size = os.path.getsize(f)
                print(f"  {os.path.basename(f)}: {size} bytes")
    
    print("\nTest PASSED!")
