# PEMFC 数据可视化工具 v2.0

基于模块化架构的质子交换膜燃料电池(PEMFC)数据可视化与分析工具。

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动GUI分析工具

```bash
python gui/analyzer_gui.py
```

## 项目架构

```
PEMFC_plots/
├── config/                 # 全局配置模块
│   ├── __init__.py
│   └── global_style.py     # matplotlib样式、字体、配色预设
│
├── data_reader/            # 数据读取模块
│   ├── __init__.py
│   ├── base.py             # 通用读取、列名标准化、数据验证
│   ├── csv_reader.py       # CSV读取（自动编码/分隔符检测）
│   ├── excel_reader.py     # Excel读取
│   └── txt_reader.py       # TXT读取
│
├── data_processor/         # 数据处理模块
│   ├── __init__.py
│   ├── polarization.py     # 功率计算、Tafel斜率、效率
│   ├── impedance.py        # 圆拟合、EIS参数提取
│   ├── temperature.py      # 温升曲线、HFR衰减
│   └── fitting.py          # 线性/多项式/指数/幂函数拟合
│
├── plotter/                # 绘图模块
│   ├── __init__.py
│   ├── polarization_plot.py    # 极化曲线绘图
│   ├── eis_plot.py             # 阻抗谱绘图
│   ├── temperature_plot.py     # 温升/HFR绘图
│   └── perturbation_plot.py    # 扰动图绘图
│
├── exporter/               # 导出模块
│   ├── __init__.py
│   ├── image_export.py     # PNG/PDF/SVG/TIFF/EPS导出
│   └── data_export.py      # CSV/Excel/JSON导出
│
├── gui/                    # GUI模块
│   ├── __init__.py
│   └── analyzer_gui.py     # tkinter分析界面（瘦客户端）
│
├── PEMFC分析/              # 原版GUI（备份）
│   ├── fuel_cell_analyzer.py
│   └── ...
│
├── archive/                # 历史脚本归档
│   ├── draw_pyqt.py        # 原draw.py (PySide6)
│   └── *.py                # 11个独立绘图脚本
│
└── README.md               # 本文件
```

## 模块使用示例

### 1. 配置模块 (config)

```python
from config import apply_style, get_color, create_figure

# 应用Nature期刊风格
apply_style('nature')

# 创建图表
fig, ax = create_figure('nature', 'single_column', dpi=300)

# 获取颜色
color = get_color(0, 'npg')  # Nature红色
```

### 2. 数据读取 (data_reader)

```python
from data_reader import read_data

# 自动检测格式并读取
df = read_data('data.csv')

# 验证数据
from data_reader import validate_data
is_valid, msg = validate_data(df)
```

### 3. 数据处理 (data_processor)

```python
from data_processor import polarization, impedance, fitting

# 极化曲线分析
result = polarization.polarization_analysis(current_density, voltage)
print(f"最大功率: {result['max_power_info']['max_power']:.4f} W/cm²")

# 圆拟合
xc, yc, R = impedance.fit_circle(zreal, zimag)

# 自动拟合
best_fit = fitting.auto_fit(x, y)
```

### 4. 绘图 (plotter)

```python
from plotter import plot_polarization, plot_eis

# 绘制极化曲线
fig, ax = plot_polarization(current_density, voltage, label='Metal Foam')

# 绘制阻抗谱
fig, ax = plot_eis(zreal, zimag, scale_factor=25)
```

### 5. 导出 (exporter)

```python
from exporter import save_figure, export_data

# 保存图表
save_figure(fig, 'output/plot', formats=['png', 'pdf'])

# 导出数据
export_data(df, 'output/data', formats=['csv', 'excel'])
```

## 风格预设

| 预设 | 说明 | 适用场景 |
|------|------|----------|
| `nature` | Nature期刊风格 | 学术论文 |
| `science` | Science/AAAS风格 | 学术论文 |
| `custom` | 自定义科研风格 | 通用 |
| `minimal` | 简洁风格 | 快速预览 |

## 颜色方案

| 方案 | 说明 |
|------|------|
| `npg` | Nature Publishing Group配色 |
| `science` | Science/AAAS配色 |
| `custom` | 自定义配色 |

## 依赖

- Python 3.7+
- matplotlib >= 3.5.0
- numpy >= 1.21.0
- pandas >= 1.3.0
- openpyxl >= 3.0.0
- scipy >= 1.7.0

## 历史脚本

原根目录的11个独立绘图脚本已归档至 `archive/` 目录，核心功能已迁移至模块化架构。如需参考原始实现，可查看归档文件。

## 版本历史

- **v2.0** (2026-06-01): 模块化重构，创建5个功能模块 + GUI瘦客户端
- **v1.0** (2026-02-28): 初始版本，单体GUI工具
