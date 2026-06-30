# -*- coding: utf-8 -*-
"""
图片导出模块

提供图表的多格式保存功能。
"""

import os
import matplotlib.pyplot as plt
from typing import Optional, List, Tuple


def save_figure(fig: plt.Figure,
                filename: str,
                formats: Optional[List[str]] = None,
                dpi: int = 300,
                bbox_inches: str = 'tight',
                transparent: bool = False,
                facecolor: str = 'white',
                **kwargs) -> List[str]:
    """
    保存图表到文件
    
    Parameters
    ----------
    fig : Figure
        图表对象
    filename : str
        文件名（不含扩展名）
    formats : list, optional
        输出格式列表，默认 ['png', 'pdf']
    dpi : int
        分辨率
    bbox_inches : str
        边界框设置
    transparent : bool
        是否透明背景
    facecolor : str
        背景颜色
    
    Returns
    -------
    list
        保存的文件路径列表
    """
    if formats is None:
        formats = ['png', 'pdf']
    
    saved_files = []
    
    for fmt in formats:
        output_path = f"{filename}.{fmt}"
        
        # 确保目录存在
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        
        # 保存
        fig.savefig(
            output_path,
            format=fmt,
            dpi=dpi,
            bbox_inches=bbox_inches,
            transparent=transparent,
            facecolor=facecolor if not transparent else None,
            **kwargs
        )
        
        saved_files.append(output_path)
    
    return saved_files


def save_figure_batch(figures: dict,
                      output_dir: str,
                      prefix: str = '',
                      formats: Optional[List[str]] = None,
                      dpi: int = 300,
                      **kwargs) -> dict:
    """
    批量保存多个图表
    
    Parameters
    ----------
    figures : dict
        {name: Figure} 字典
    output_dir : str
        输出目录
    prefix : str
        文件名前缀
    formats : list, optional
        输出格式列表
    dpi : int
        分辨率
    
    Returns
    -------
    dict
        {name: [file_paths]} 保存结果
    """
    results = {}
    
    for name, fig in figures.items():
        filename = os.path.join(output_dir, f"{prefix}{name}" if prefix else name)
        saved_files = save_figure(fig, filename, formats=formats, dpi=dpi, **kwargs)
        results[name] = saved_files
    
    return results


def export_to_tiff(fig: plt.Figure,
                   filename: str,
                   dpi: int = 300,
                   **kwargs) -> str:
    """
    导出为TIFF格式（适合学术投稿）
    
    Parameters
    ----------
    fig : Figure
        图表对象
    filename : str
        文件名
    dpi : int
        分辨率
    
    Returns
    -------
    str
        保存的文件路径
    """
    output_path = f"{filename}.tiff"
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    fig.savefig(
        output_path,
        format='tiff',
        dpi=dpi,
        bbox_inches='tight',
        **kwargs
    )
    
    return output_path


def export_to_eps(fig: plt.Figure,
                  filename: str,
                  **kwargs) -> str:
    """
    导出为EPS格式（适合LaTeX）
    
    Parameters
    ----------
    fig : Figure
        图表对象
    filename : str
        文件名
    
    Returns
    -------
    str
        保存的文件路径
    """
    output_path = f"{filename}.eps"
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    
    fig.savefig(
        output_path,
        format='eps',
        bbox_inches='tight',
        **kwargs
    )
    
    return output_path


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    import numpy as np
    
    print("=== Image Export Module Test ===")
    
    # 创建测试图表
    fig, ax = plt.subplots(figsize=(3.5, 2.8), dpi=100)
    ax.plot([0, 1, 2], [0, 1, 4])
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    
    # 测试保存
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        filename = os.path.join(tmpdir, 'test_plot')
        saved = save_figure(fig, filename, formats=['png', 'pdf'], dpi=100)
        print(f"Saved files: {saved}")
        
        # 检查文件是否存在
        for f in saved:
            if os.path.exists(f):
                size = os.path.getsize(f)
                print(f"  {os.path.basename(f)}: {size} bytes")
    
    plt.close()
    
    print("\nTest PASSED!")
