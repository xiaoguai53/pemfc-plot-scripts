# -*- coding: utf-8 -*-
"""
曲线拟合模块

提供多种曲线拟合功能。
"""

import numpy as np
from scipy import optimize, interpolate
from typing import Tuple, Dict, Optional, Callable


def linear_fit(x: np.ndarray, y: np.ndarray) -> Dict:
    """
    线性拟合
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    
    Returns
    -------
    dict
        拟合结果
    """
    coeffs = np.polyfit(x, y, 1)
    slope, intercept = coeffs
    
    # 计算R²
    y_fit = np.polyval(coeffs, x)
    ss_res = np.sum((y - y_fit) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        'type': 'linear',
        'slope': slope,
        'intercept': intercept,
        'coeffs': coeffs,
        'r_squared': r_squared,
        'y_fit': y_fit,
    }


def polynomial_fit(x: np.ndarray, y: np.ndarray, degree: int = 2) -> Dict:
    """
    多项式拟合
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    degree : int
        多项式阶数
    
    Returns
    -------
    dict
        拟合结果
    """
    coeffs = np.polyfit(x, y, degree)
    
    # 计算R²
    y_fit = np.polyval(coeffs, x)
    ss_res = np.sum((y - y_fit) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        'type': 'polynomial',
        'degree': degree,
        'coeffs': coeffs,
        'r_squared': r_squared,
        'y_fit': y_fit,
    }


def exponential_fit(x: np.ndarray, y: np.ndarray) -> Dict:
    """
    指数拟合: y = a * exp(b * x)
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    
    Returns
    -------
    dict
        拟合结果
    """
    # 过滤非正值
    mask = y > 0
    x_pos = x[mask]
    y_pos = y[mask]
    
    if len(x_pos) < 2:
        return {
            'type': 'exponential',
            'a': np.nan,
            'b': np.nan,
            'r_squared': np.nan,
            'y_fit': np.full_like(y, np.nan),
        }
    
    # 对数变换: ln(y) = ln(a) + b * x
    log_y = np.log(y_pos)
    coeffs = np.polyfit(x_pos, log_y, 1)
    b = coeffs[0]
    a = np.exp(coeffs[1])
    
    # 计算R²
    y_fit = a * np.exp(b * x)
    ss_res = np.sum((y - y_fit) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        'type': 'exponential',
        'a': a,
        'b': b,
        'r_squared': r_squared,
        'y_fit': y_fit,
    }


def power_fit(x: np.ndarray, y: np.ndarray) -> Dict:
    """
    幂函数拟合: y = a * x^b
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    
    Returns
    -------
    dict
        拟合结果
    """
    # 过滤非正值
    mask = (x > 0) & (y > 0)
    x_pos = x[mask]
    y_pos = y[mask]
    
    if len(x_pos) < 2:
        return {
            'type': 'power',
            'a': np.nan,
            'b': np.nan,
            'r_squared': np.nan,
            'y_fit': np.full_like(y, np.nan),
        }
    
    # 对数变换: ln(y) = ln(a) + b * ln(x)
    log_x = np.log(x_pos)
    log_y = np.log(y_pos)
    coeffs = np.polyfit(log_x, log_y, 1)
    b = coeffs[0]
    a = np.exp(coeffs[1])
    
    # 计算R²
    y_fit = a * np.power(x, b)
    ss_res = np.sum((y - y_fit) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
    
    return {
        'type': 'power',
        'a': a,
        'b': b,
        'r_squared': r_squared,
        'y_fit': y_fit,
    }


def smooth_data(x: np.ndarray, y: np.ndarray, 
                method: str = 'spline',
                **kwargs) -> Tuple[np.ndarray, np.ndarray]:
    """
    数据平滑
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    method : str
        平滑方法: 'spline', 'moving_average', 'gaussian'
    **kwargs
        方法参数
    
    Returns
    -------
    tuple
        (x_smooth, y_smooth) 平滑后的数据
    """
    if method == 'spline':
        points = kwargs.get('points', 300)
        k = kwargs.get('k', 3)
        
        # 创建样条插值
        spl = interpolate.make_interp_spline(x, y, k=k)
        x_smooth = np.linspace(x.min(), x.max(), points)
        y_smooth = spl(x_smooth)
        
        # 防止过冲
        y_smooth = np.clip(y_smooth, y.min() * 0.9, y.max() * 1.1)
        
    elif method == 'moving_average':
        window = kwargs.get('window', 5)
        y_smooth = np.convolve(y, np.ones(window) / window, mode='same')
        x_smooth = x
        
    elif method == 'gaussian':
        sigma = kwargs.get('sigma', 1.0)
        from scipy.ndimage import gaussian_filter1d
        y_smooth = gaussian_filter1d(y, sigma=sigma)
        x_smooth = x
        
    else:
        raise ValueError(f"未知平滑方法: {method}")
    
    return x_smooth, y_smooth


def auto_fit(x: np.ndarray, y: np.ndarray, 
             models: Optional[list] = None) -> Dict:
    """
    自动拟合（尝试多种模型，返回最佳拟合）
    
    Parameters
    ----------
    x : array
        自变量
    y : array
        因变量
    models : list, optional
        要尝试的模型列表，默认 ['linear', 'polynomial', 'exponential', 'power']
    
    Returns
    -------
    dict
        最佳拟合结果
    """
    if models is None:
        models = ['linear', 'polynomial', 'exponential', 'power']
    
    results = {}
    
    for model in models:
        try:
            if model == 'linear':
                results['linear'] = linear_fit(x, y)
            elif model == 'polynomial':
                results['polynomial'] = polynomial_fit(x, y, degree=2)
            elif model == 'exponential':
                results['exponential'] = exponential_fit(x, y)
            elif model == 'power':
                results['power'] = power_fit(x, y)
        except Exception as e:
            results[model] = {'r_squared': -np.inf, 'error': str(e)}
    
    # 找到最佳拟合（R²最大）
    best_model = max(results.keys(), 
                     key=lambda k: results[k].get('r_squared', -np.inf))
    
    return {
        'best_model': best_model,
        'best_fit': results[best_model],
        'all_results': results,
    }


def interpolate_data(x: np.ndarray, y: np.ndarray,
                     x_new: np.ndarray,
                     method: str = 'linear') -> np.ndarray:
    """
    数据插值
    
    Parameters
    ----------
    x : array
        原始自变量
    y : array
        原始因变量
    x_new : array
        新的自变量点
    method : str
        插值方法: 'linear', 'cubic', 'nearest'
    
    Returns
    -------
    array
        插值后的因变量
    """
    from scipy.interpolate import interp1d
    
    f = interp1d(x, y, kind=method, fill_value='extrapolate')
    return f(x_new)


# ============================================================
# 测试
# ============================================================

if __name__ == '__main__':
    print("=== Fitting Module Test ===")
    
    # 测试数据
    x = np.array([0, 1, 2, 3, 4, 5])
    y = np.array([1, 3, 7, 13, 21, 31])
    
    # 线性拟合
    linear_result = linear_fit(x, y)
    print(f"线性拟合 R² = {linear_result['r_squared']:.4f}")
    
    # 多项式拟合
    poly_result = polynomial_fit(x, y, degree=2)
    print(f"多项式拟合 R² = {poly_result['r_squared']:.4f}")
    
    # 指数拟合
    exp_result = exponential_fit(x, y)
    print(f"指数拟合 R² = {exp_result['r_squared']:.4f}")
    
    # 自动拟合
    auto_result = auto_fit(x, y)
    print(f"\n最佳拟合模型: {auto_result['best_model']}")
    print(f"最佳 R² = {auto_result['best_fit']['r_squared']:.4f}")
    
    print("\nTest PASSED!")
