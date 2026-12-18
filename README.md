# PEMFC 数据可视化工具 v3.0

基于模块化架构的质子交换膜燃料电池(PEMFC)数据可视化与分析工具。

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 正式单图与批量出图

在仓库根目录和项目虚拟环境中运行。以下两个输入文件仅含模拟数据，面积与片数均为演示值。

```shell
python -m atlas examples/synthetic_A.csv examples/synthetic_B.csv --area-cm2 10 --cells 5 --output outputs/demo --labels A B
```

每个 UTF-8 CSV 只放一条连续、单向的扫描支路，列名为 `current_A` 和 `stack_voltage_V`。每个文件生成一张堆压与毛功率双轴图、一个带派生量的 CSV。传入 2–4 个文件时另出单片均压和功率密度对比。各组沿用自己的采样点，未插值。比较前核对各组的片数、活性面积、工况和取样窗是否可比。整批共用一个面积和片数。输出目录必须为新目录。

- 输入电流带正负号，单位 A。电流密度 = 电流 / 单片有效面积。毛功率 = 电流 × 堆压。单片均压 = 堆压 / 片数。功率密度 = 毛功率 / (单片有效面积 × 片数)。
- 仅使用已确认有效的端子电流和堆压。命令不会校验传感器、工况或求解器收敛。输入为平台均值时，均值之积可能与逐样本功率的均值不同。已有独立功率列时可直接使用下方绘图接口。
- 不接受缺失值、重复电流或混合升降载。先在项目中明确处理和筛选规则。保留原表、异常记录和未入选支路。输出的 `manifest.json` 记录输入文件名、SHA-256、面积、片数及图表索引。
- 每图输出 6.4 × 4.4 英寸、600 DPI 的 PNG（3840 × 2640）与可编辑文字的 SVG。英文与数字优先 Times New Roman，中文优先微软雅黑。换机排版请核实实际字体。配置在 [gong2024.mplstyle](config/gong2024.mplstyle)。Gong2024 为个人样式名。
- 图例同时避让左右轴的曲线。空间不足时调整 `ylim`、`right_ylim`、`columns` 或标签长度。密集时序可设置 `marker=""`。请检查导出后的图例、标注、双轴配色和单位。

```python
from plotter import Curve, plot_single, save_single
import matplotlib.pyplot as plt

# 以下为模拟数据
j = [0, 0.2, 0.4, 0.6]
fig, ax = plot_single(
    [Curve(j, [4.8, 4.3, 4.0, 3.82], "电堆电压")],
    xlabel="电流密度 / A cm⁻²", ylabel="电堆电压 / V",
    right=[Curve(j, [0, 8.6, 16, 22.92], "毛功率")], right_ylabel="毛功率 / W",
)
save_single(fig, "outputs/example", formats=("png", "svg"))
plt.close(fig)
```

`plot_single` 在局部样式上下文创建独立画布，可直接用于温度、阻抗和其他已处理指标。仅当已经核实输入为同一电堆的总量时使用 `stack_metrics`。自建画布可通过 `create_figure('gong2024')` 和 `config.save_figure` 保存。已有 v2 GUI 和诊断接口沿用原来的布局和参数。

### 回归测试

```shell
python -m unittest discover -s tests -v
```

测试用虚拟数据检查单位、符号、单调性、坐标范围、图例避让、画布与分辨率、文件保护及旧接口。真实实验数据与输出请保存在仓库外。

### 启动GUI分析工具

```bash
python gui/analyzer_gui.py
```

## 项目架构

```
PEMFC_plots/
├── atlas.py                # 单支路及同向多组出图命令
├── examples/               # 模拟输入
├── tests/                  # 单元测试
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
│   ├── publication.py          # 单幅、双轴、单位换算和导出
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
| `gong2024` | 粗体坐标、实心圆与空心方、四边内刻度 | 论文与汇报单图 |
| `nature` | Nature期刊风格 | 学术论文 |
| `science` | Science/AAAS风格 | 学术论文 |
| `custom` | 自定义科研风格 | 通用 |
| `minimal` | 简洁风格 | 快速预览 |

## 颜色方案

| 方案 | 说明 |
|------|------|
| `gong2024` | 蓝、红、橙、青绿、紫 |
| `npg` | Nature Publishing Group配色 |
| `science` | Science/AAAS配色 |
| `custom` | 自定义配色 |

## 依赖

- Python 3.8+
- matplotlib >= 3.6.0
- numpy >= 1.21.0
- pandas >= 1.3.0
- openpyxl >= 3.0.0
- scipy >= 1.7.0

## 历史脚本

原根目录的11个独立绘图脚本已归档至 `archive/` 目录，核心功能已迁移至模块化架构。如需参考原始实现，可查看归档文件。

## 版本历史

- **v3.0.0** (2026-12-19) 新增 Gong2024 单图预设、独立绘图与批量导出、单位和输入检查、模拟样例与测试，修复全局配色及尺寸覆盖。
- **v2.0** (2026-06-01): 模块化重构，创建5个功能模块 + GUI瘦客户端
- **v1.0** (2026-02-28): 初始版本，单体GUI工具
