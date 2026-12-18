# -*- coding: utf-8 -*-
"""
PEMFC_plots 全局样式配置模块

提供统一的matplotlib样式管理，支持多种期刊风格预设。
所有绘图脚本应导入此模块获取一致的样式配置。

用法：
    from config.global_style import apply_style, get_preset
    
    # 应用默认Nature风格
    apply_style()
    
    # 应用自定义预设
    apply_style('science')
    
    # 获取预设配置字典
    config = get_preset('nature')
"""

import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib import cycler, rcParams, rc_params_from_file
from typing import Dict, Optional


# ============================================================
# 颜色预设 (Color Palettes)
# ============================================================

# Nature Publishing Group (NPG) 配色
NPG_COLORS = {
    'red': '#E64B35',
    'blue': '#3C5488',
    'teal': '#4DBBD5',
    'green': '#00A087',
    'orange': '#F39B7F',
    'purple': '#8491B4',
    'brown': '#91D1C2',
    'pink': '#DC0000',
}

# Science/AAAS 配色
SCIENCE_COLORS = {
    'blue': '#3B4CC0',
    'red': '#B40426',
    'green': '#4AC16D',
    'orange': '#F7941D',
    'purple': '#7B68EE',
    'teal': '#00CED1',
}

# 自定义科研配色 (基于项目现有脚本提取)
CUSTOM_COLORS = {
    'blue': '#1f77b4',
    'green': '#2ca02c',
    'red': '#d62728',
    'purple': '#9467bd',
    'brown': '#8c564b',
    'pink': '#e377c2',
    'gray': '#7f7f7f',
    'teal': '#5B9BD5',
}


# ============================================================
# 尺寸预设 (Figure Sizes)
# ============================================================

# 英寸到厘米转换
INCH_TO_CM = 2.54

# 标准期刊尺寸 (单位: 英寸)
FIGURE_SIZES = {
    'single_column': (3.5, 2.8),      # 单栏宽度 ~90mm
    'single_column_tall': (3.5, 4.0),  # 单栏宽度，高度增加
    'half_page': (5.0, 3.5),           # 半页
    'two_thirds': (6.0, 4.0),          # 2/3页
    'full_page': (7.0, 5.0),           # 全页
    'square': (4.0, 4.0),              # 方形图
    'wide': (8.0, 4.0),                # 宽幅图
    'presentation': (10.0, 6.0),       # 演示用
}

# 常用DPI
DPI_PRESETS = {
    'screen': 100,
    'print': 300,
    'high_quality': 600,
}


# ============================================================
# 期刊风格预设 (Journal Style Presets)
# ============================================================

def _nature_style() -> Dict:
    """Nature期刊风格配置"""
    return {
        'font.family': 'serif',
        'font.serif': ['Times New Roman', 'SimSun', 'serif'],
        'mathtext.fontset': 'stix',
        'font.size': 10,
        'axes.titlesize': 14,
        'axes.labelsize': 12,
        'xtick.labelsize': 11,
        'ytick.labelsize': 11,
        'legend.fontsize': 10,
        'axes.linewidth': 0.8,
        'axes.labelweight': 'bold',
        'axes.titleweight': 'bold',
        'xtick.major.width': 0.8,
        'ytick.major.width': 0.8,
        'xtick.minor.width': 0.5,
        'ytick.minor.width': 0.5,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'xtick.major.size': 4,
        'ytick.major.size': 4,
        'xtick.minor.size': 2,
        'ytick.minor.size': 2,
        'lines.linewidth': 1.5,
        'lines.markersize': 6,
        'legend.framealpha': 0.8,
        'legend.frameon': False,
        'axes.unicode_minus': False,
        'figure.dpi': 300,
    }


def _science_style() -> Dict:
    """Science/AAAS期刊风格配置"""
    return {
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
        'mathtext.fontset': 'dejavusans',
        'font.size': 8,
        'axes.titlesize': 9,
        'axes.labelsize': 8,
        'xtick.labelsize': 7,
        'ytick.labelsize': 7,
        'legend.fontsize': 7,
        'axes.linewidth': 0.5,
        'axes.labelweight': 'normal',
        'axes.titleweight': 'normal',
        'xtick.major.width': 0.5,
        'ytick.major.width': 0.5,
        'xtick.minor.width': 0.3,
        'ytick.minor.width': 0.3,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'xtick.major.size': 3,
        'ytick.major.size': 3,
        'xtick.minor.size': 1.5,
        'ytick.minor.size': 1.5,
        'lines.linewidth': 1.0,
        'lines.markersize': 4,
        'legend.framealpha': 0.8,
        'legend.frameon': False,
        'axes.unicode_minus': False,
        'figure.dpi': 300,
    }


def _custom_style() -> Dict:
    """自定义科研风格 (基于项目现有脚本)"""
    return {
        'font.family': 'serif',
        'font.serif': ['Times New Roman', 'DejaVu Serif'],
        'mathtext.fontset': 'stix',
        'font.size': 12,
        'axes.titlesize': 14,
        'axes.labelsize': 12,
        'xtick.labelsize': 11,
        'ytick.labelsize': 11,
        'legend.fontsize': 10,
        'axes.linewidth': 1.2,
        'axes.labelweight': 'normal',
        'axes.titleweight': 'normal',
        'xtick.major.width': 1.0,
        'ytick.major.width': 1.0,
        'xtick.minor.width': 0.6,
        'ytick.minor.width': 0.6,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'xtick.major.size': 4,
        'ytick.major.size': 4,
        'xtick.minor.size': 2,
        'ytick.minor.size': 2,
        'lines.linewidth': 1.5,
        'lines.markersize': 6,
        'legend.framealpha': 0.8,
        'legend.frameon': False,
        'axes.unicode_minus': False,
        'figure.dpi': 300,
    }


def _minimal_style() -> Dict:
    """简洁风格 (适合快速预览)"""
    return {
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'DejaVu Sans'],
        'mathtext.fontset': 'dejavusans',
        'font.size': 10,
        'axes.titlesize': 12,
        'axes.labelsize': 10,
        'xtick.labelsize': 9,
        'ytick.labelsize': 9,
        'legend.fontsize': 9,
        'axes.linewidth': 0.8,
        'axes.labelweight': 'normal',
        'axes.titleweight': 'normal',
        'xtick.major.width': 0.8,
        'ytick.major.width': 0.8,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': False,
        'ytick.right': False,
        'lines.linewidth': 1.5,
        'lines.markersize': 5,
        'legend.frameon': True,
        'axes.unicode_minus': False,
        'figure.dpi': 100,
    }


def _gong_style() -> Dict:
    """Load only the keys declared by the publication preset."""
    style = Path(__file__).with_name("gong2024.mplstyle")
    return dict(rc_params_from_file(str(style), use_default_template=False,
                                    fail_on_error=True))


_gong = _gong_style()
GONG2024_COLORS = dict(zip(
    ("blue", "red", "orange", "teal", "purple"),
    _gong["axes.prop_cycle"].by_key()["color"],
))
FIGURE_SIZES['gong2024'] = tuple(_gong['figure.figsize'])


# 预设注册表
STYLE_PRESETS = {
    'gong2024': _gong_style,
    'nature': _nature_style,
    'science': _science_style,
    'custom': _custom_style,
    'minimal': _minimal_style,
}


# ============================================================
# 核心函数 (Core Functions)
# ============================================================

def get_preset(preset_name: str = 'nature') -> Dict:
    """
    获取指定预设的配置字典
    
    Parameters
    ----------
    preset_name : str
        预设名称: 'gong2024', 'nature', 'science', 'custom', 'minimal'
    
    Returns
    -------
    dict
        matplotlib配置字典
    
    Raises
    ------
    ValueError
        如果预设名称不存在
    """
    if preset_name not in STYLE_PRESETS:
        available = ', '.join(STYLE_PRESETS.keys())
        raise ValueError(f"未知预设 '{preset_name}'，可用预设: {available}")
    
    return STYLE_PRESETS[preset_name]()


def get_colors(palette_name: str = 'npg') -> Dict:
    """
    获取颜色配置
    
    Parameters
    ----------
    palette_name : str
        调色板名称: 'gong2024', 'npg', 'science', 'custom'
    
    Returns
    -------
    dict
        颜色字典
    """
    palettes = {
        'gong2024': GONG2024_COLORS,
        'npg': NPG_COLORS,
        'science': SCIENCE_COLORS,
        'custom': CUSTOM_COLORS,
    }
    
    if palette_name not in palettes:
        available = ', '.join(palettes.keys())
        raise ValueError(f"未知调色板 '{palette_name}'，可用调色板: {available}")
    
    return palettes[palette_name]


def get_figure_size(size_name: str = 'single_column') -> tuple:
    """
    获取图表尺寸
    
    Parameters
    ----------
    size_name : str
        尺寸名称: 'single_column', 'half_page', 'full_page', etc.
    
    Returns
    -------
    tuple
        (width, height) 单位: 英寸
    """
    if size_name not in FIGURE_SIZES:
        available = ', '.join(FIGURE_SIZES.keys())
        raise ValueError(f"未知尺寸 '{size_name}'，可用尺寸: {available}")
    
    return FIGURE_SIZES[size_name]


def apply_style(preset_name: str = 'nature',
                colors: Optional[str] = None,
                figsize: Optional[str] = None,
                dpi: Optional[int] = None) -> Dict:
    """
    应用样式配置到全局matplotlib

    Parameters
    ----------
    preset_name : str
        预设名称: 'gong2024', 'nature', 'science', 'custom', 'minimal'
    colors : str, optional
        调色板名称: 'gong2024', 'npg', 'science', 'custom'
    figsize : str, optional
        图表尺寸名称: 'single_column', 'half_page', etc.
    dpi : int, optional
        图像分辨率

    Returns
    -------
    dict
        应用的配置字典（可用于恢复）
    """
    # Validate overrides before touching global rcParams. Return all changed keys.
    config = get_preset(preset_name)
    if dpi is not None:
        config['figure.dpi'] = dpi
    if colors is not None:
        config['axes.prop_cycle'] = cycler(color=list(get_colors(colors).values()))
    if figsize is not None:
        config['figure.figsize'] = get_figure_size(figsize)
    original_config = {key: rcParams[key] for key in config}
    rcParams.update(config)
    return original_config


def create_figure(preset: str = 'nature',
                  size: Optional[str] = None,
                  dpi: Optional[int] = None,
                  subplot_kw: Optional[Dict] = None):
    """
    创建配置好的图表对象
    
    Parameters
    ----------
    preset : str
        样式预设
    size : str
        图表尺寸
    dpi : int
        分辨率
    subplot_kw : dict, optional
        子图参数
    
    Returns
    -------
    tuple
        (fig, ax) 图表和坐标轴对象
    """
    if size is None:
        size = 'gong2024' if preset == 'gong2024' else 'single_column'
    if dpi is None:
        dpi = _gong['figure.dpi'] if preset == 'gong2024' else 300
    apply_style(preset, dpi=dpi)
    
    # 获取尺寸
    fig_size = get_figure_size(size)
    
    # 创建图表
    if subplot_kw is None:
        fig, ax = plt.subplots(figsize=fig_size, dpi=dpi)
    else:
        fig, ax = plt.subplots(figsize=fig_size, dpi=dpi, **subplot_kw)
    
    if preset == 'gong2024':
        fig._gong2024 = True
    return fig, ax


def get_color(index: int = 0, palette: str = 'npg') -> str:
    """
    按索引获取颜色
    
    Parameters
    ----------
    index : int
        颜色索引
    palette : str
        调色板名称
    
    Returns
    -------
    str
        颜色十六进制值
    """
    colors = get_colors(palette)
    color_list = list(colors.values())
    return color_list[index % len(color_list)]


# ============================================================
# 辅助函数 (Utility Functions)
# ============================================================

def apply_axes_style(ax, 
                     linewidth: float = None,
                     tick_params: bool = True,
                     grid: bool = False,
                     grid_alpha: float = 0.3):
    """
    应用坐标轴样式
    
    Parameters
    ----------
    ax : matplotlib.axes.Axes
        坐标轴对象
    linewidth : float, optional
        边框线宽
    tick_params : bool
        是否应用刻度参数
    grid : bool
        是否显示网格
    grid_alpha : float
        网格透明度
    """
    if linewidth is not None:
        for spine in ax.spines.values():
            spine.set_linewidth(linewidth)
    
    if tick_params:
        ax.tick_params(which='both', top=True, right=True, direction='in')
        ax.tick_params(
            which='major',
            length=rcParams.get('xtick.major.size', 4),
            width=rcParams.get('xtick.major.width', 0.8)
        )
    
    if grid:
        ax.grid(True, alpha=grid_alpha, linestyle='--', linewidth=0.5)


def save_figure(fig, 
                filename: str,
                formats: tuple = ('png', 'pdf'),
                dpi: Optional[int] = None,
                bbox_inches: Optional[str] = None,
                transparent: bool = False):
    """
    保存图表到文件
    
    Parameters
    ----------
    fig : matplotlib.figure.Figure
        图表对象
    filename : str
        文件名（不含扩展名）
    formats : tuple
        输出格式: ('png', 'pdf', 'svg')
    dpi : int
        分辨率
    bbox_inches : str
        边界框设置
    transparent : bool
        是否透明背景
    """
    single = getattr(fig, '_gong2024', False)
    if dpi is None:
        dpi = _gong['savefig.dpi'] if single else 300
    if bbox_inches is None and not single:
        bbox_inches = 'tight'
    for fmt in formats:
        output_path = f"{filename}.{fmt}"
        fig.savefig(
            output_path,
            format=fmt,
            dpi=dpi,
            bbox_inches=bbox_inches,
            transparent=transparent,
            facecolor='white' if not transparent else None
        )
        print(f"已保存: {output_path}")


# ============================================================
# 导出列表
# ============================================================

__all__ = [
    # 核心函数
    'apply_style',
    'get_preset',
    'get_colors',
    'get_color',
    'get_figure_size',
    'create_figure',
    'apply_axes_style',
    'save_figure',

    # 颜色常量
    'NPG_COLORS',
    'SCIENCE_COLORS',
    'CUSTOM_COLORS',
    'GONG2024_COLORS',

    # 尺寸常量
    'FIGURE_SIZES',
    'DPI_PRESETS',

    # 预设注册表
    'STYLE_PRESETS',
]


# ============================================================
# 模块测试 (Module Test)
# ============================================================

if __name__ == '__main__':
    # 测试预设获取
    print("可用预设:", list(STYLE_PRESETS.keys()))
    print("可用调色板:", ['gong2024', 'npg', 'science', 'custom'])
    print("可用尺寸:", list(FIGURE_SIZES.keys()))
    
    # 测试颜色获取
    print("\nNPG颜色:")
    for name, color in NPG_COLORS.items():
        print(f"  {name}: {color}")
    
    # 测试创建图表
    print("\n创建测试图表...")
    fig, ax = create_figure('nature', 'single_column', 100)
    ax.plot([0, 1, 2], [0, 1, 4], label='Test')
    ax.set_xlabel('X Axis')
    ax.set_ylabel('Y Axis')
    ax.set_title('Test Plot')
    ax.legend()
    apply_axes_style(ax, linewidth=1.0, grid=True)
    
    print("图表创建成功！")
    print(f"图表尺寸: {fig.get_size_inches()}")
    print(f"DPI: {fig.dpi}")
