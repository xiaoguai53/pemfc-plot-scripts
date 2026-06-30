# -*- coding: utf-8 -*-
"""
数据读取基础模块

提供通用的数据读取、标准化和验证功能。
"""

import os
import pandas as pd
from typing import Optional, Dict, List, Tuple


# ============================================================
# 列名映射配置
# ============================================================

# 电流密度列名映射
CURRENT_DENSITY_NAMES = [
    'current', 'current density', 'i', 'j',
    '电流密度', '电流', 'current density (a/cm2)',
    'current density (a cm-2)', 'current density (a/cm²)',
]

# 电压列名映射
VOLTAGE_NAMES = [
    'voltage', 'v', 'e', 'u', 'cell voltage', 'potential',
    '电压', '电压 (v)', 'voltage (v)',
]

# 功率密度列名映射
POWER_NAMES = [
    'power', 'power density', 'p',
    '功率', '功率密度', 'power density (w/cm2)',
    'power density (w cm-2)', 'power density (w/cm²)',
]

# 温度列名映射
TEMPERATURE_NAMES = [
    'temperature', 'temp', 't',
    '温度', '温度 (°c)', 'temperature (°c)',
]

# 时间列名映射
TIME_NAMES = [
    'time', 't', 's',
    '时间', '时间 (s)', 'time (s)',
]

# 阻抗列名映射
IMPEDANCE_REAL_NAMES = [
    'zreal', 'z_real', 'z\'', 'real(z)',
    '实部', '阻抗实部',
]

IMPEDANCE_IMAG_NAMES = [
    'zimag', 'z_imag', 'z\'\'', '-imag(z)', 'neg_zimag',
    '虚部', '阻抗虚部',
]


# ============================================================
# 列名标准化
# ============================================================

def _build_column_mapping() -> Dict[str, str]:
    """构建列名映射字典"""
    mapping = {}
    
    # 电流密度
    target = 'Current Density'
    for name in CURRENT_DENSITY_NAMES:
        mapping[name.lower().strip()] = target
    
    # 电压
    target = 'Voltage'
    for name in VOLTAGE_NAMES:
        mapping[name.lower().strip()] = target
    
    # 功率密度
    target = 'Power Density'
    for name in POWER_NAMES:
        mapping[name.lower().strip()] = target
    
    # 温度
    target = 'Temperature'
    for name in TEMPERATURE_NAMES:
        mapping[name.lower().strip()] = target
    
    # 时间
    target = 'Time'
    for name in TIME_NAMES:
        mapping[name.lower().strip()] = target
    
    # 阻抗实部
    target = 'Zreal'
    for name in IMPEDANCE_REAL_NAMES:
        mapping[name.lower().strip()] = target
    
    # 阻抗虚部
    target = 'Zimag'
    for name in IMPEDANCE_IMAG_NAMES:
        mapping[name.lower().strip()] = target
    
    return mapping


COLUMN_MAPPING = _build_column_mapping()


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    标准化DataFrame列名
    
    Parameters
    ----------
    df : pd.DataFrame
        原始数据
    
    Returns
    -------
    pd.DataFrame
        列名已标准化的数据
    """
    df = df.copy()
    
    # 重命名列（忽略大小写）
    rename_map = {}
    for col in df.columns:
        col_lower = col.lower().strip()
        if col_lower in COLUMN_MAPPING:
            rename_map[col] = COLUMN_MAPPING[col_lower]
    
    if rename_map:
        df = df.rename(columns=rename_map)
    
    return df


# ============================================================
# 数据验证
# ============================================================

def validate_data(df: pd.DataFrame, 
                  required_cols: Optional[List[str]] = None,
                  min_rows: int = 1) -> Tuple[bool, str]:
    """
    验证数据质量
    
    Parameters
    ----------
    df : pd.DataFrame
        待验证数据
    required_cols : list, optional
        必需列名列表。默认检查 'Current Density' 和 'Voltage'
    min_rows : int
        最小行数
    
    Returns
    -------
    tuple
        (is_valid, message) 是否有效及原因
    """
    if df is None or df.empty:
        return False, "数据为空"
    
    if len(df) < min_rows:
        return False, f"数据行数不足，需要至少{min_rows}行，实际{len(df)}行"
    
    # 检查必需列
    if required_cols is None:
        # 默认检查电流密度和电压
        required_cols = ['Current Density', 'Voltage']
    
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        # 尝试检查是否有近似列名
        available = list(df.columns)
        return False, f"缺少必需列: {missing_cols}，可用列: {available}"
    
    # 检查NaN值
    for col in required_cols:
        if col in df.columns and df[col].isnull().any():
            return False, f"列 '{col}' 包含空值"
    
    return True, "数据验证通过"


# ============================================================
# 统一读取接口
# ============================================================

def read_data(file_path: str, 
              auto_standardize: bool = True,
              validate: bool = True,
              **kwargs) -> pd.DataFrame:
    """
    统一数据读取接口
    
    自动检测文件格式并读取数据。
    
    Parameters
    ----------
    file_path : str
        文件路径
    auto_standardize : bool
        是否自动标准化列名
    validate : bool
        是否验证数据质量
    **kwargs
        传递给底层读取函数的参数
    
    Returns
    -------
    pd.DataFrame
        读取的数据
    
    Raises
    ------
    FileNotFoundError
        文件不存在
    ValueError
        不支持的文件格式或数据验证失败
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    # 根据扩展名选择读取函数
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.csv':
        from .csv_reader import read_csv
        df = read_csv(file_path, **kwargs)
    elif ext in ['.xlsx', '.xls']:
        from .excel_reader import read_excel
        df = read_excel(file_path, **kwargs)
    elif ext == '.txt':
        from .txt_reader import read_txt
        df = read_txt(file_path, **kwargs)
    else:
        raise ValueError(f"不支持的文件格式: {ext}，支持: .csv, .xlsx, .xls, .txt")
    
    # 标准化列名
    if auto_standardize:
        df = standardize_columns(df)
    
    # 验证数据
    if validate:
        is_valid, message = validate_data(df)
        if not is_valid:
            raise ValueError(f"数据验证失败: {message}")
    
    return df


# ============================================================
# 数据集管理
# ============================================================

class DataSet:
    """数据集封装类"""
    
    def __init__(self, data: pd.DataFrame, name: str, file_path: str = None):
        self.data = data
        self.name = name
        self.file_path = file_path
        self.import_time = pd.Timestamp.now()
        self._metadata = {}
    
    @property
    def shape(self) -> Tuple[int, int]:
        return self.data.shape
    
    @property
    def columns(self) -> List[str]:
        return list(self.data.columns)
    
    def __repr__(self) -> str:
        return f"DataSet(name='{self.name}', shape={self.shape})"


def load_datasets(file_paths: List[str], 
                  auto_standardize: bool = True) -> Dict[str, DataSet]:
    """
    批量加载数据集
    
    Parameters
    ----------
    file_paths : list
        文件路径列表
    auto_standardize : bool
        是否自动标准化列名
    
    Returns
    -------
    dict
        {name: DataSet} 字典
    """
    datasets = {}
    
    for file_path in file_paths:
        try:
            df = read_data(file_path, auto_standardize=auto_standardize, validate=False)
            name = os.path.splitext(os.path.basename(file_path))[0]
            
            # 避免重名
            original_name = name
            counter = 1
            while name in datasets:
                name = f"{original_name}_{counter}"
                counter += 1
            
            datasets[name] = DataSet(df, name, file_path)
        except Exception as e:
            print(f"警告: 加载 {file_path} 失败: {e}")
    
    return datasets


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    # 测试列名映射
    print("列名映射数量:", len(COLUMN_MAPPING))
    print("\n电流密度相关列名:")
    for name in CURRENT_DENSITY_NAMES:
        mapped = COLUMN_MAPPING.get(name.lower().strip(), '未映射')
        print(f"  {name} -> {mapped}")
    
    # 测试标准化
    import numpy as np
    test_df = pd.DataFrame({
        'current': [0, 0.5, 1.0],
        'voltage': [0.9, 0.7, 0.5],
    })
    standardized = standardize_columns(test_df)
    print("\n标准化前:", list(test_df.columns))
    print("标准化后:", list(standardized.columns))
    
    # 测试验证
    is_valid, msg = validate_data(standardized)
    print(f"\n验证结果: {is_valid}, {msg}")
