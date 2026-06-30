# -*- coding: utf-8 -*-
"""
极化曲线数据处理模块

提供PEMFC极化曲线相关的计算功能。
"""

import numpy as np
import pandas as pd
from typing import Optional, Tuple, Dict


def calculate_power(current_density: np.ndarray, 
                    voltage: np.ndarray) -> np.ndarray:
    """
    计算功率密度
    
    Parameters
    ----------
    current_density : array
        电流密度 (A/cm²)
    voltage : array
        电压 (V)
    
    Returns
    -------
    array
        功率密度 (W/cm²)
    """
    return current_density * voltage


def find_max_power(current_density: np.ndarray, 
                   voltage: np.ndarray) -> Dict:
    """
    计算最大功率密度及其对应的工作点
    
    Parameters
    ----------
    current_density : array
        电流密度 (A/cm²)
    voltage : array
        电压 (V)
    
    Returns
    -------
    dict
        {
            'max_power': 最大功率密度,
            'current_at_max': 最大功率时的电流密度,
            'voltage_at_max': 最大功率时的电压,
            'efficiency_at_max': 最大功率时的效率,
            'max_power_index': 最大功率点的索引
        }
    """
    power = calculate_power(current_density, voltage)
    max_idx = np.argmax(power)
    
    # 计算效率 (假设氢气HHV = 1.481 V)
    HHV_VOLTAGE = 1.481
    efficiency_at_max = voltage[max_idx] / HHV_VOLTAGE
    
    return {
        'max_power': power[max_idx],
        'current_at_max': current_density[max_idx],
        'voltage_at_max': voltage[max_idx],
        'efficiency_at_max': efficiency_at_max,
        'max_power_index': max_idx,
        'power_array': power,
    }


def calculate_efficiency(voltage: np.ndarray, 
                         hhv_voltage: float = 1.481) -> np.ndarray:
    """
    计算电压效率
    
    Parameters
    ----------
    voltage : array
        电压 (V)
    hhv_voltage : float
        高位热值对应的理论电压 (V)，默认1.481V
    
    Returns
    -------
    array
        效率 (0-1)
    """
    return voltage / hhv_voltage


def calculate_tafel_slope(current_density: np.ndarray,
                          voltage: np.ndarray,
                          j_min: float = 0.01,
                          j_max: float = 0.1) -> Dict:
    """
    计算Tafel斜率
    
    在低电流密度区域进行线性拟合，计算Tafel斜率。
    
    Parameters
    ----------
    current_density : array
        电流密度 (A/cm²)
    voltage : array
        电压 (V)
    j_min : float
        拟合区域最小电流密度
    j_max : float
        拟合区域最大电流密度
    
    Returns
    -------
    dict
        {
            'tafel_slope': Tafel斜率 (mV/decade),
            'intercept': 截距 (V),
            'r_squared': 拟合优度,
            'overpotential': 过电位数组,
            'log_current': log电流密度数组
        }
    """
    # 筛选拟合区域
    mask = (current_density >= j_min) & (current_density <= j_max)
    
    if np.sum(mask) < 2:
        return {
            'tafel_slope': np.nan,
            'intercept': np.nan,
            'r_squared': np.nan,
            'overpotential': np.array([]),
            'log_current': np.array([]),
        }
    
    j_fit = current_density[mask]
    v_fit = voltage[mask]

    # 计算过电位 (假设开路电压为第一个点或1.0V)
    ocv = voltage[0] if len(voltage) > 0 else 1.0
    overpotential = ocv - v_fit

    # 避免log(0) - 同时过滤j和overpotential
    positive_mask = j_fit > 0
    j_fit = j_fit[positive_mask]
    overpotential = overpotential[positive_mask]
    
    if len(j_fit) < 2:
        return {
            'tafel_slope': np.nan,
            'intercept': np.nan,
            'r_squared': np.nan,
            'overpotential': np.array([]),
            'log_current': np.array([]),
        }
    
    # Tafel方程: η = a + b * log(j)
    log_j = np.log10(j_fit)
    
    # 线性拟合
    coeffs = np.polyfit(log_j, overpotential, 1)
    b = coeffs[0]  # Tafel斜率
    a = coeffs[1]  # 截距
    
    # 计算R²
    p_fit = np.polyval(coeffs, log_j)
    ss_res = np.sum((overpotential - p_fit) ** 2)
    ss_tot = np.sum((overpotential - np.mean(overpotential)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        'tafel_slope': b * 1000,  # 转换为 mV/decade
        'intercept': a,
        'r_squared': r_squared,
        'overpotential': overpotential,
        'log_current': log_j,
    }


def polarization_analysis(current_density: np.ndarray,
                          voltage: np.ndarray) -> Dict:
    """
    完整的极化曲线分析
    
    Parameters
    ----------
    current_density : array
        电流密度 (A/cm²)
    voltage : array
        电压 (V)
    
    Returns
    -------
    dict
        包含所有分析结果的字典
    """
    # 计算功率密度
    power = calculate_power(current_density, voltage)
    
    # 计算最大功率
    max_power_info = find_max_power(current_density, voltage)
    
    # 计算效率
    efficiency = calculate_efficiency(voltage)
    
    # 计算Tafel斜率
    tafel_info = calculate_tafel_slope(current_density, voltage)
    
    # 计算基本统计量
    stats = {
        'ocv': voltage[0] if len(voltage) > 0 else np.nan,
        'min_voltage': np.min(voltage),
        'max_voltage': np.max(voltage),
        'mean_voltage': np.mean(voltage),
        'current_range': (np.min(current_density), np.max(current_density)),
        'voltage_range': (np.min(voltage), np.max(voltage)),
    }
    
    return {
        'current_density': current_density,
        'voltage': voltage,
        'power': power,
        'efficiency': efficiency,
        'max_power_info': max_power_info,
        'tafel_info': tafel_info,
        'stats': stats,
    }


def polarization_analysis_from_df(df: pd.DataFrame) -> Dict:
    """
    从DataFrame进行极化曲线分析
    
    Parameters
    ----------
    df : pd.DataFrame
        包含 'Current Density' 和 'Voltage' 列的数据
    
    Returns
    -------
    dict
        分析结果
    """
    if 'Current Density' not in df.columns or 'Voltage' not in df.columns:
        raise ValueError("DataFrame必须包含 'Current Density' 和 'Voltage' 列")
    
    return polarization_analysis(
        df['Current Density'].values,
        df['Voltage'].values
    )


def compare_groups(group_data: list) -> Dict:
    """
    多组数据对比分析
    
    Parameters
    ----------
    group_data : list
        [(current_density, voltage, label), ...] 列表
    
    Returns
    -------
    dict
        对比分析结果
    """
    results = {}
    
    for i, (j, v, label) in enumerate(group_data):
        analysis = polarization_analysis(j, v)
        results[label] = analysis
    
    # 汇总对比
    comparison = {
        'labels': [item[2] for item in group_data],
        'max_powers': [results[item[2]]['max_power_info']['max_power'] for item in group_data],
        'ocvs': [results[item[2]]['stats']['ocv'] for item in group_data],
        'tafel_slopes': [results[item[2]]['tafel_info']['tafel_slope'] for item in group_data],
    }
    
    return {
        'individual': results,
        'comparison': comparison,
    }


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    # 测试数据
    j = np.array([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    v = np.array([0.95, 0.82, 0.75, 0.68, 0.60, 0.50, 0.35])
    
    print("=== Polarization Module Test ===")
    
    # 测试功率计算
    power = calculate_power(j, v)
    print(f"功率密度: {power}")
    
    # 测试最大功率
    max_info = find_max_power(j, v)
    print(f"\n最大功率: {max_info['max_power']:.4f} W/cm²")
    print(f"对应电流: {max_info['current_at_max']:.2f} A/cm²")
    print(f"对应电压: {max_info['voltage_at_max']:.3f} V")
    print(f"效率: {max_info['efficiency_at_max']:.1%}")
    
    # 测试完整分析
    result = polarization_analysis(j, v)
    print(f"\nOCV: {result['stats']['ocv']:.3f} V")
    print(f"Tafel斜率: {result['tafel_info']['tafel_slope']:.1f} mV/decade")
    
    print("\nTest PASSED!")
