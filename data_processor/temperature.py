# -*- coding: utf-8 -*-
"""
温度数据处理模块

提供PEMFC温度相关的数据处理功能。
"""

import numpy as np
from typing import Tuple, Dict, Optional


def generate_temperature_curve(start_temp: float,
                               target_temp: float,
                               target_time: float,
                               time_step: float = 0.1,
                               jump_amplitude: float = 4.0,
                               tau: float = 6.0,
                               noise_std: float = 0.1,
                               window_size: int = 8,
                               seed: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    生成带波动的非线性温升曲线
    
    Parameters
    ----------
    start_temp : float
        起始温度 (°C)
    target_temp : float
        目标温度 (°C)
    target_time : float
        目标时间 (s)
    time_step : float
        时间步长 (s)
    jump_amplitude : float
        初始跳变幅度
    tau : float
        时间常数
    noise_std : float
        噪声标准差
    window_size : int
        平滑窗口大小
    seed : int, optional
        随机种子
    
    Returns
    -------
    tuple
        (time, temperature) 时间和温度数组
    """
    # 时间轴
    t = np.arange(0, target_time * 1.2, time_step)
    
    # 模拟初始陡峭温升（指数响应）
    T_initial_jump = jump_amplitude * (1 - np.exp(-t / tau))
    
    # 模拟线性温升
    remaining_temp_rise = (target_temp - start_temp) - jump_amplitude
    slope = remaining_temp_rise / target_time if target_time > 0 else 0
    T_linear = slope * t
    
    # 添加噪声
    if seed is not None:
        np.random.seed(seed)
    else:
        np.random.seed(int(target_time))
    
    noise = np.random.normal(0, noise_std, size=len(t))
    
    # 合成
    T = start_temp + T_initial_jump + T_linear + noise
    
    # 平滑处理
    if window_size > 1:
        T_smooth = np.convolve(T, np.ones(window_size) / window_size, mode='same')
        T_smooth[:window_size] = T[:window_size]  # 保留初始部分
    else:
        T_smooth = T
    
    return t, T_smooth


def generate_hfr_curve(start_val: float,
                       end_val: float,
                       decay_rate: float,
                       duration: float,
                       time_step: float = 0.1,
                       noise_std: float = 0.035,
                       seed: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    生成HFR衰减曲线
    
    Parameters
    ----------
    start_val : float
        初始阻抗 (Ω·cm²)
    end_val : float
        稳态阻抗 (Ω·cm²)
    decay_rate : float
        衰减速率
    duration : float
        持续时间 (s)
    time_step : float
        时间步长 (s)
    noise_std : float
        噪声标准差
    seed : int, optional
        随机种子
    
    Returns
    -------
    tuple
        (time, hfr) 时间和阻抗数组
    """
    t = np.arange(0, duration, time_step)
    
    # 指数衰减模型: HFR = H_final + (H_start - H_final) * e^(-kt)
    hfr_clean = end_val + (start_val - end_val) * np.exp(-decay_rate * t)
    
    # 添加噪声
    if seed is not None:
        np.random.seed(seed)
    else:
        np.random.seed(int(decay_rate * 100))
    
    noise = np.random.normal(0, noise_std, size=len(t))
    hfr_final = hfr_clean + noise
    
    return t, hfr_final


def calculate_cold_start_time(time: np.ndarray,
                              temperature: np.ndarray,
                              target_temp: float = 0.0) -> Dict:
    """
    计算冷启动时间
    
    Parameters
    ----------
    time : array
        时间数组
    temperature : array
        温度数组
    target_temp : float
        目标温度 (°C)
    
    Returns
    -------
    dict
        {
            'cold_start_time': 冷启动时间,
            'reached_target': 是否达到目标,
            'final_temp': 最终温度
        }
    """
    # 找到达到目标温度的时间点
    reached_indices = np.where(temperature >= target_temp)[0]
    
    if len(reached_indices) > 0:
        cold_start_time = time[reached_indices[0]]
        reached_target = True
    else:
        cold_start_time = np.nan
        reached_target = False
    
    return {
        'cold_start_time': cold_start_time,
        'reached_target': reached_target,
        'final_temp': temperature[-1] if len(temperature) > 0 else np.nan,
    }


def compare_cold_start(group_data: list) -> Dict:
    """
    对比多组冷启动数据
    
    Parameters
    ----------
    group_data : list
        [(time, temperature, label), ...] 列表
    
    Returns
    -------
    dict
        对比结果
    """
    results = {}
    
    for t, T, label in group_data:
        cold_start_info = calculate_cold_start_time(t, T)
        results[label] = {
            'time': t,
            'temperature': T,
            'cold_start_info': cold_start_info,
        }
    
    # 汇总对比
    comparison = {
        'labels': [item[2] for item in group_data],
        'cold_start_times': [results[item[2]]['cold_start_info']['cold_start_time'] for item in group_data],
    }
    
    return {
        'individual': results,
        'comparison': comparison,
    }


def analyze_temperature_stability(time: np.ndarray,
                                  temperature: float,
                                  time_window: float = 10.0,
                                  temp_std_threshold: float = 0.5) -> Dict:
    """
    分析温度稳定性
    
    Parameters
    ----------
    time : array
        时间数组
    temperature : array
        温度数组
    time_window : float
        分析时间窗口 (s)
    temp_std_threshold : float
        温度标准差阈值
    
    Returns
    -------
    dict
        稳定性分析结果
    """
    if len(time) < 2 or len(temperature) < 2:
        return {
            'is_stable': False,
            'mean_temp': np.nan,
            'std_temp': np.nan,
            'stability_score': np.nan,
        }
    
    # 计算基本统计量
    mean_temp = np.mean(temperature)
    std_temp = np.std(temperature)
    
    # 计算稳定性评分 (0-1, 1表示完全稳定)
    if std_temp < temp_std_threshold:
        stability_score = 1.0 - (std_temp / temp_std_threshold)
    else:
        stability_score = 0.0
    
    return {
        'is_stable': std_temp < temp_std_threshold,
        'mean_temp': mean_temp,
        'std_temp': std_temp,
        'stability_score': stability_score,
    }


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    print("=== Temperature Module Test ===")
    
    # 测试温升曲线生成
    t, T = generate_temperature_curve(-15, 0, 150, seed=42)
    print(f"时间范围: {t[0]:.1f} - {t[-1]:.1f} s")
    print(f"温度范围: {T.min():.2f} - {T.max():.2f} °C")
    
    # 测试冷启动时间计算
    cold_start = calculate_cold_start_time(t, T, target_temp=0)
    print(f"\n冷启动时间: {cold_start['cold_start_time']:.1f} s")
    print(f"是否达到目标: {cold_start['reached_target']}")
    
    # 测试HFR曲线生成
    t_hfr, hfr = generate_hfr_curve(1.85, 1.15, 0.015, 160, seed=42)
    print(f"\nHFR范围: {hfr.min():.3f} - {hfr.max():.3f} Ω·cm²")
    
    print("\nTest PASSED!")
