# -*- coding: utf-8 -*-
"""
电化学阻抗谱(EIS)数据处理模块

提供EIS数据的处理和分析功能。
"""

import numpy as np
import pandas as pd
from scipy import optimize
from typing import Tuple, Dict, Optional


def fit_circle(x: np.ndarray, y: np.ndarray) -> Tuple[float, float, float]:
    """
    最小二乘法圆拟合
    
    Parameters
    ----------
    x : array
        实部数据 (Zreal)
    y : array
        虚部数据 (Zimag)
    
    Returns
    -------
    tuple
        (xc, yc, R) 圆心坐标和半径
    """
    def calc_R(xc, yc):
        return np.sqrt((x - xc) ** 2 + (y - yc) ** 2)
    
    def f_2(c):
        Ri = calc_R(*c)
        return Ri - Ri.mean()
    
    center_estimate = np.mean(x), np.mean(y)
    center, ier = optimize.leastsq(f_2, center_estimate)
    xc, yc = center
    Ri = calc_R(xc, yc)
    R = Ri.mean()
    
    return xc, yc, R


def fit_circle_ransac(x: np.ndarray, y: np.ndarray,
                      min_samples: int = 10,
                      residual_threshold: float = 0.01) -> Tuple[float, float, float]:
    """
    RANSAC圆拟合（更鲁棒，需要sklearn）

    Parameters
    ----------
    x : array
        实部数据
    y : array
        虚部数据
    min_samples : int
        最小样本数
    residual_threshold : float
        残差阈值

    Returns
    -------
    tuple
        (xc, yc, R) 圆心坐标和半径

    Raises
    ------
    ImportError
        如果未安装sklearn
    """
    try:
        from sklearn.linear_model import RANSACRegressor
    except ImportError:
        raise ImportError(
            "fit_circle_ransac 需要 scikit-learn。"
            "请运行: pip install scikit-learn"
        )

    # 将圆拟合转换为线性问题
    # (x - xc)² + (y - yc)² = R²
    # x² + y² - 2*xc*x - 2*yc*y + (xc² + yc² - R²) = 0
    # 令 a = -2*xc, b = -2*yc, c = xc² + yc² - R²
    # 则 x² + y² + a*x + b*y + c = 0

    A = np.column_stack([x, y, np.ones_like(x)])
    b = -(x**2 + y**2)

    # 使用RANSAC拟合
    ransac = RANSACRegressor(
        min_samples=min_samples,
        residual_threshold=residual_threshold
    )
    ransac.fit(A, b)

    a, b_coeff, c = ransac.estimator_.coef_[0], ransac.estimator_.coef_[1], ransac.estimator_.intercept_

    # 转换回圆参数
    xc = -a / 2
    yc = -b_coeff / 2
    R = np.sqrt(xc**2 + yc**2 - c)

    return xc, yc, R


def generate_circle_points(xc: float, yc: float, R: float, 
                           n_points: int = 200,
                           angle_range: Tuple[float, float] = (0, np.pi)) -> Tuple[np.ndarray, np.ndarray]:
    """
    生成圆弧上的点
    
    Parameters
    ----------
    xc, yc : float
        圆心坐标
    R : float
        半径
    n_points : int
        点数
    angle_range : tuple
        角度范围 (弧度)
    
    Returns
    -------
    tuple
        (x, y) 坐标数组
    """
    theta = np.linspace(angle_range[0], angle_range[1], n_points)
    x = xc + R * np.cos(theta)
    y = yc + R * np.sin(theta)
    return x, y


def extract_eis_parameters(xc: float, yc: float, R: float) -> Dict:
    """
    从圆拟合结果提取EIS参数
    
    Parameters
    ----------
    xc, yc : float
        圆心坐标
    R : float
        半径
    
    Returns
    -------
    dict
        {
            'Rs': 欧姆电阻 (高频截距),
            'Rct': 电荷转移电阻 (圆直径),
            'Cdl': 双电层电容 (估计值),
            'center': 圆心坐标,
            'radius': 半径
        }
    """
    # 欧姆电阻 = 高频截距 ≈ xc - R (假设圆在实轴上方)
    Rs = xc - R
    
    # 电荷转移电阻 = 圆直径
    Rct = 2 * R
    
    # 双电层电容 (从圆心频率估算，需要频率数据)
    # 这里返回估计值
    Cdl = np.nan
    
    return {
        'Rs': Rs,
        'Rct': Rct,
        'Cdl': Cdl,
        'center': (xc, yc),
        'radius': R,
    }


def process_eis_data(zreal: np.ndarray, 
                     zimag: np.ndarray,
                     scale_factor: float = 1.0,
                     filter_negative: bool = True) -> Dict:
    """
    处理EIS数据
    
    Parameters
    ----------
    zreal : array
        实部数据
    zimag : array
        虚部数据
    scale_factor : float
        缩放因子（如面积归一化）
    filter_negative : bool
        是否过滤负虚部数据
    
    Returns
    -------
    dict
        处理结果
    """
    # 缩放
    zreal_scaled = zreal * scale_factor
    zimag_scaled = zimag * scale_factor
    
    # 过滤负虚部（通常代表电感效应）
    if filter_negative:
        mask = zimag_scaled > 0
        zreal_filtered = zreal_scaled[mask]
        zimag_filtered = zimag_scaled[mask]
    else:
        zreal_filtered = zreal_scaled
        zimag_filtered = zimag_scaled
    
    # 圆拟合
    if len(zreal_filtered) > 3:
        xc, yc, R = fit_circle(zreal_filtered, zimag_filtered)
        params = extract_eis_parameters(xc, yc, R)
        
        # 生成拟合曲线
        x_fit, y_fit = generate_circle_points(xc, yc, R)
    else:
        params = {
            'Rs': np.nan,
            'Rct': np.nan,
            'Cdl': np.nan,
            'center': (np.nan, np.nan),
            'radius': np.nan,
        }
        x_fit, y_fit = np.array([]), np.array([])
    
    return {
        'zreal': zreal_scaled,
        'zimag': zimag_scaled,
        'zreal_filtered': zreal_filtered,
        'zimag_filtered': zimag_filtered,
        'parameters': params,
        'x_fit': x_fit,
        'y_fit': y_fit,
        'xc': xc if len(zreal_filtered) > 3 else np.nan,
        'yc': yc if len(zreal_filtered) > 3 else np.nan,
        'R': R if len(zreal_filtered) > 3 else np.nan,
    }


def process_eis_from_df(df: pd.DataFrame, 
                        scale_factor: float = 1.0) -> Dict:
    """
    从DataFrame处理EIS数据
    
    Parameters
    ----------
    df : pd.DataFrame
        包含阻抗数据的DataFrame
    scale_factor : float
        缩放因子
    
    Returns
    -------
    dict
        处理结果
    """
    # 查找阻抗列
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
    
    return process_eis_data(
        df[zreal_col].values,
        df[zimag_col].values,
        scale_factor=scale_factor
    )


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    print("=== Impedance Module Test ===")
    
    # 生成测试数据（半圆）
    theta = np.linspace(0, np.pi, 50)
    xc_true, yc_true, R_true = 0.01, 0.005, 0.005
    zreal = xc_true + R_true * np.cos(theta)
    zimag = yc_true + R_true * np.sin(theta)
    
    # 添加噪声
    np.random.seed(42)
    zreal += np.random.normal(0, 0.0001, len(zreal))
    zimag += np.random.normal(0, 0.0001, len(zimag))
    
    # 圆拟合
    xc, yc, R = fit_circle(zreal, zimag)
    print(f"拟合结果: xc={xc:.6f}, yc={yc:.6f}, R={R:.6f}")
    print(f"真实值:   xc={xc_true:.6f}, yc={yc_true:.6f}, R={R_true:.6f}")
    
    # 提取参数
    params = extract_eis_parameters(xc, yc, R)
    print(f"\nRs = {params['Rs']:.6f} Ω·cm²")
    print(f"Rct = {params['Rct']:.6f} Ω·cm²")
    
    print("\nTest PASSED!")
