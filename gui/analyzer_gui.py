# -*- coding: utf-8 -*-
"""
PEMFC 燃料电池数据分析工具 (瘦客户端版)

基于模块化架构的GUI应用，调用以下模块：
- config: 全局样式配置
- data_reader: 数据读取
- data_processor: 数据处理
- plotter: 绘图
- exporter: 结果导出

用法：
    python gui/analyzer_gui.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
import os
import sys
import json
import datetime
from typing import Optional, Dict, Any

# 添加项目根目录到路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 导入项目模块
from config import apply_style, get_color, create_figure, save_figure as config_save_figure
from data_reader import read_data, standardize_columns, validate_data
from data_processor import polarization, impedance, temperature, fitting
from plotter import plot_polarization, plot_polarization_comparison, plot_eis, plot_temperature
from exporter import save_figure, export_data


class FuelCellAnalyzer:
    """燃料电池数据分析工具 - 瘦客户端版"""

    def __init__(self, root):
        self.root = root
        self.root.title("燃料电池数据分析工具 v2.0")
        self.root.geometry("1200x800")

        # 数据存储
        self.data_sets: Dict[str, Dict] = {}
        self.current_data: Optional[pd.DataFrame] = None
        self.current_dataset_name: Optional[str] = None
        self.analysis_results: Dict[str, Dict] = {}

        # 应用样式
        apply_style('nature', dpi=100)

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        """创建GUI组件"""
        # 顶部菜单
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导入数据", command=self.import_data)
        file_menu.add_command(label="导出图片", command=self.export_image)
        file_menu.add_command(label="导出数据", command=self.export_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        analysis_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="分析", menu=analysis_menu)
        analysis_menu.add_command(label="极化曲线分析", command=self.polarization_analysis)
        analysis_menu.add_command(label="多组数据对比", command=self.compare_multiple)
        analysis_menu.add_command(label="简单拟合", command=self.simple_fit)
        analysis_menu.add_separator()
        analysis_menu.add_command(label="保存分析结果", command=self.save_analysis_results)
        analysis_menu.add_command(label="加载分析结果", command=self.load_analysis_results)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 左侧控制面板
        control_frame = ttk.LabelFrame(main_frame, text="控制面板")
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # 数据选择
        ttk.Label(control_frame, text="数据集:").pack(pady=5)
        self.dataset_var = tk.StringVar()
        self.dataset_combo = ttk.Combobox(control_frame, textvariable=self.dataset_var,
                                          state="readonly", width=25)
        self.dataset_combo.pack(fill=tk.X, padx=5, pady=5)
        self.dataset_combo.bind("<<ComboboxSelected>>", self.on_dataset_select)

        # 操作按钮
        ttk.Button(control_frame, text="导入数据", command=self.import_data).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(control_frame, text="分析极化曲线", command=self.polarization_analysis).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(control_frame, text="多组对比", command=self.compare_multiple).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(control_frame, text="简单拟合", command=self.simple_fit).pack(fill=tk.X, padx=5, pady=2)

        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        # 交互式模式开关
        self.interactive_var = tk.BooleanVar(value=False)
        interactive_check = ttk.Checkbutton(control_frame, text="交互模式(点击剔除)",
                                           variable=self.interactive_var,
                                           command=self.toggle_interactive_mode)
        interactive_check.pack(fill=tk.X, padx=5, pady=2)

        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        ttk.Button(control_frame, text="导出图片", command=self.export_image).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(control_frame, text="导出数据", command=self.export_data).pack(fill=tk.X, padx=5, pady=2)

        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        ttk.Button(control_frame, text="保存分析结果", command=self.save_analysis_results).pack(fill=tk.X, padx=5, pady=2)
        ttk.Button(control_frame, text="加载分析结果", command=self.load_analysis_results).pack(fill=tk.X, padx=5, pady=2)

        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        ttk.Button(control_frame, text="清除所有数据", command=self.clear_all_data).pack(fill=tk.X, padx=5, pady=2)

        # 中间图表区域
        plot_frame = ttk.LabelFrame(main_frame, text="图表区域")
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.fig, self.ax = create_figure('nature', 'single_column', dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # 右侧参数显示面板
        params_frame = ttk.LabelFrame(main_frame, text="分析结果")
        params_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

        params_text_frame = ttk.Frame(params_frame)
        params_text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.params_text = tk.Text(params_text_frame, width=35, height=25,
                                   font=('Consolas', 9), wrap=tk.WORD)
        params_scrollbar = ttk.Scrollbar(params_text_frame, orient=tk.VERTICAL,
                                         command=self.params_text.yview)
        self.params_text.configure(yscrollcommand=params_scrollbar.set)

        params_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.params_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.params_text.insert(tk.END, "导入数据后将显示\n分析结果信息")
        self.params_text.config(state=tk.DISABLED)

        # 状态栏
        self.status_bar = ttk.Label(self.root, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # 交互式绘图状态
        self.interactive_mode = False
        self.current_line = None  # 用于picker的线条对象

    # ============================================================
    # 数据导入
    # ============================================================

    def import_data(self):
        """导入数据文件"""
        file_paths = filedialog.askopenfilenames(
            title="选择数据文件",
            filetypes=[
                ("CSV文件", "*.csv"),
                ("Excel文件", "*.xlsx *.xls"),
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
        )

        if not file_paths:
            return

        for file_path in file_paths:
            try:
                # 使用data_reader模块读取数据
                data = read_data(file_path, auto_standardize=True, validate=False)

                # 验证数据
                is_valid, msg = validate_data(data)
                if not is_valid:
                    messagebox.showwarning("警告", f"文件 {os.path.basename(file_path)}: {msg}")
                    continue

                # 生成数据集名称
                dataset_name = os.path.splitext(os.path.basename(file_path))[0]
                original_name = dataset_name
                counter = 1
                while dataset_name in self.data_sets:
                    dataset_name = f"{original_name}_{counter}"
                    counter += 1

                # 保存数据集
                self.data_sets[dataset_name] = {
                    'data': data,
                    'file_path': file_path,
                    'import_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'data_points': len(data),
                    'columns': list(data.columns)
                }

                # 更新界面
                self.dataset_combo['values'] = list(self.data_sets.keys())
                if len(self.data_sets) == 1:
                    self.dataset_combo.set(dataset_name)
                    self.on_dataset_select()

                self.status_bar.config(text=f"已导入: {dataset_name} ({len(data)} 个数据点)")

            except Exception as e:
                messagebox.showerror("错误", f"导入 {os.path.basename(file_path)} 失败:\n{str(e)}")

    def on_dataset_select(self, event=None):
        """选择数据集时更新图表"""
        dataset_name = self.dataset_var.get()
        if dataset_name in self.data_sets:
            self.current_data = self.data_sets[dataset_name]['data']
            self.current_dataset_name = dataset_name
            self.update_plot()

    def update_plot(self):
        """更新图表显示"""
        if self.current_data is None:
            return

        # 如果在交互模式，使用带picker的版本
        if self.interactive_mode:
            self.update_plot_with_picker()
            return

        self.ax.clear()

        if 'Current Density' in self.current_data.columns and 'Voltage' in self.current_data.columns:
            current_density = self.current_data['Current Density'].values
            voltage = self.current_data['Voltage'].values

            # 使用plotter模块绘制
            self.current_line, = self.ax.plot(current_density, voltage,
                        marker='o', markersize=4, markerfacecolor='white',
                        markeredgewidth=0.8, markeredgecolor=get_color(0, 'npg'),
                        color=get_color(0, 'npg'), lw=1.0, linestyle='-',
                        label='Voltage')

            # 绘制功率曲线
            power = current_density * voltage
            ax2 = self.ax.twinx()
            ax2.plot(current_density, power,
                    marker='s', markersize=4, markerfacecolor='white',
                    markeredgewidth=0.8, markeredgecolor=get_color(0, 'npg'),
                    color=get_color(0, 'npg'), lw=1.0, linestyle='--',
                    alpha=0.7, label='Power')

            self.ax.set_xlabel('Current density / A cm$^{-2}$')
            self.ax.set_ylabel('Voltage / V')
            ax2.set_ylabel('Power density / W cm$^{-2}$')

            # 设置范围
            self.ax.set_xlim(0, current_density.max() * 1.05)
            self.ax.set_ylim(0, voltage.max() * 1.1)
            ax2.set_ylim(0, power.max() * 1.2)

            # 图例
            lines1, labels1 = self.ax.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            self.ax.legend(lines1 + lines2, labels1 + labels2, loc='best', frameon=False)

            self.canvas.draw()

    def toggle_interactive_mode(self):
        """切换交互模式（点击剔除异常点）"""
        self.interactive_mode = self.interactive_var.get()
        if self.interactive_mode:
            self.status_bar.config(text="交互模式已开启：点击数据点可剔除异常值")
            # 重新绑定picker事件
            self.canvas.mpl_connect('pick_event', self.on_pick)
        else:
            self.status_bar.config(text="交互模式已关闭")
            # 断开picker事件（通过重新创建canvas）
            # 注意：tkinter的canvas不支持disconnect，需要重新绑定

    def on_pick(self, event):
        """处理点击事件，剔除异常点"""
        if not self.interactive_mode:
            return

        if self.current_line is None or event.artist != self.current_line:
            return

        if self.current_data is None:
            return

        # 获取点击的索引
        ind = event.ind[0]

        # 确认删除
        if messagebox.askyesno("确认剔除", f"确定要剔除第 {ind} 个数据点吗？"):
            # 删除数据点
            self.current_data = self.current_data.drop(
                self.current_data.index[ind]
            ).reset_index(drop=True)

            # 更新数据集
            if self.current_dataset_name in self.data_sets:
                self.data_sets[self.current_dataset_name]['data'] = self.current_data
                self.data_sets[self.current_dataset_name]['data_points'] = len(self.current_data)

            # 更新图表
            self.update_plot_with_picker()
            self.status_bar.config(text=f"已剔除第 {ind} 个数据点，剩余 {len(self.current_data)} 个数据点")

    def update_plot_with_picker(self):
        """更新图表并启用picker（交互模式）"""
        if self.current_data is None:
            return

        self.ax.clear()

        if 'Current Density' in self.current_data.columns and 'Voltage' in self.current_data.columns:
            current_density = self.current_data['Current Density'].values
            voltage = self.current_data['Voltage'].values

            # 绘制数据点，启用picker
            self.current_line, = self.ax.plot(current_density, voltage,
                        marker='o', markersize=6, markerfacecolor='white',
                        markeredgewidth=0.8, markeredgecolor=get_color(0, 'npg'),
                        color=get_color(0, 'npg'), lw=1.0, linestyle='-',
                        label='Voltage', picker=5, pickradius=5)

            # 绘制功率曲线
            power = current_density * voltage
            ax2 = self.ax.twinx()
            ax2.plot(current_density, power,
                    marker='s', markersize=4, markerfacecolor='white',
                    markeredgewidth=0.8, markeredgecolor=get_color(0, 'npg'),
                    color=get_color(0, 'npg'), lw=1.0, linestyle='--',
                    alpha=0.7, label='Power')

            self.ax.set_xlabel('Current density / A cm$^{-2}$')
            self.ax.set_ylabel('Voltage / V')
            ax2.set_ylabel('Power density / W cm$^{-2}$')

            # 设置范围
            self.ax.set_xlim(0, current_density.max() * 1.05)
            self.ax.set_ylim(0, voltage.max() * 1.1)
            ax2.set_ylim(0, power.max() * 1.2)

            # 图例
            lines1, labels1 = self.ax.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            self.ax.legend(lines1 + lines2, labels1 + labels2, loc='best', frameon=False)

            self.canvas.draw()

    # ============================================================
    # 数据分析
    # ============================================================

    def polarization_analysis(self):
        """极化曲线分析"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先选择数据集")
            return

        if 'Current Density' not in self.current_data.columns or 'Voltage' not in self.current_data.columns:
            messagebox.showerror("错误", "数据缺少电流密度或电压列")
            return

        current_density = self.current_data['Current Density'].values
        voltage = self.current_data['Voltage'].values

        # 使用data_processor模块进行分析
        result = polarization.polarization_analysis(current_density, voltage)

        # 格式化结果文本
        max_info = result['max_power_info']
        stats = result['stats']
        tafel_info = result['tafel_info']

        result_text = f"""
极化曲线综合分析结果:
{'='*50}
【基本参数】
开路电压: {stats['ocv']:.4f} V
最大功率密度: {max_info['max_power']:.4f} W/cm²
最大功率电流: {max_info['current_at_max']:.4f} A/cm²
最大功率电压: {max_info['voltage_at_max']:.4f} V

【效率分析】
最大功率处效率: {max_info['efficiency_at_max']:.1%}

【极化特性】
Tafel斜率: {tafel_info['tafel_slope']:.1f} mV/decade
Tafel拟合R²: {tafel_info['r_squared']:.4f}

【数据范围】
电流密度: {stats['current_range'][0]:.3f} - {stats['current_range'][1]:.3f} A/cm²
电压范围: {stats['voltage_range'][0]:.3f} - {stats['voltage_range'][1]:.3f} V
        """

        # 显示分析结果
        self.show_analysis_detail(result_text)

        # 更新图表
        self.plot_comprehensive_analysis(result)

        # 保存分析结果
        self.analysis_results[self.current_dataset_name] = result
        self.update_params_display(result)

    def show_analysis_detail(self, result_text: str):
        """显示详细分析对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("详细分析结果")
        dialog.geometry("600x500")

        text_frame = ttk.Frame(dialog)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Consolas', 10))
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        text_widget.insert(tk.END, result_text)
        text_widget.config(state=tk.DISABLED)

        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(button_frame, text="关闭", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)

    def plot_comprehensive_analysis(self, result: Dict):
        """绘制综合分析图表"""
        self.ax.clear()

        current_density = result['current_density']
        voltage = result['voltage']
        power = result['power']
        max_info = result['max_power_info']

        # 绘制电压曲线
        color = get_color(0, 'npg')
        self.ax.plot(current_density, voltage,
                    marker='o', markersize=4, markerfacecolor='white',
                    markeredgewidth=0.8, markeredgecolor=color,
                    color=color, lw=1.0, linestyle='-',
                    label='Voltage')

        # 绘制功率曲线
        ax2 = self.ax.twinx()
        ax2.plot(current_density, power,
                marker='s', markersize=4, markerfacecolor='white',
                markeredgewidth=0.8, markeredgecolor=color,
                color=color, lw=1.0, linestyle='--',
                alpha=0.7, label='Power')

        # 标记最大功率点
        self.ax.axvline(x=max_info['current_at_max'], color='gray',
                       linestyle=':', alpha=0.5, label='Max Power')

        # 设置坐标轴
        self.ax.set_xlabel('Current density / A cm$^{-2}$')
        self.ax.set_ylabel('Voltage / V')
        ax2.set_ylabel('Power density / W cm$^{-2}$')

        # 设置范围
        self.ax.set_xlim(0, current_density.max() * 1.05)
        self.ax.set_ylim(0, voltage.max() * 1.1)
        ax2.set_ylim(0, power.max() * 1.2)

        # 图例
        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2, loc='best', frameon=False)

        self.canvas.draw()

    def update_params_display(self, result: Dict = None):
        """更新参数显示面板"""
        self.params_text.config(state=tk.NORMAL)
        self.params_text.delete(1.0, tk.END)

        if result is None:
            self.params_text.insert(tk.END, "导入数据后将显示\n分析结果信息")
        else:
            max_info = result['max_power_info']
            stats = result['stats']
            tafel_info = result['tafel_info']

            text = f"""当前数据集: {self.current_dataset_name}

【最大功率】
{max_info['max_power']:.4f} W/cm²
电流: {max_info['current_at_max']:.3f} A/cm²
电压: {max_info['voltage_at_max']:.3f} V

【开路电压】
{stats['ocv']:.4f} V

【Tafel斜率】
{tafel_info['tafel_slope']:.1f} mV/decade

【效率】
{max_info['efficiency_at_max']:.1%}
"""
            self.params_text.insert(tk.END, text)

        self.params_text.config(state=tk.DISABLED)

    def compare_multiple(self):
        """多组数据对比"""
        if len(self.data_sets) < 2:
            messagebox.showwarning("警告", "需要至少2个数据集才能进行对比")
            return

        # 选择要对比的数据集
        dialog = tk.Toplevel(self.root)
        dialog.title("选择对比数据集")
        dialog.geometry("300x400")

        ttk.Label(dialog, text="选择要对比的数据集:").pack(pady=10)

        listbox = tk.Listbox(dialog, selectmode=tk.MULTIPLE, width=35, height=15)
        for name in self.data_sets.keys():
            listbox.insert(tk.END, name)
        listbox.pack(padx=10, pady=5)

        result = {'selected': []}

        def confirm():
            selected_indices = listbox.curselection()
            result['selected'] = [listbox.get(i) for i in selected_indices]
            dialog.destroy()

        ttk.Button(dialog, text="确认", command=confirm).pack(pady=10)
        self.root.wait_window(dialog)

        if not result['selected'] or len(result['selected']) < 2:
            return

        # 准备对比数据
        group_data = []
        colors = [get_color(i, 'npg') for i in range(len(result['selected']))]

        for i, name in enumerate(result['selected']):
            data = self.data_sets[name]['data']
            if 'Current Density' in data.columns and 'Voltage' in data.columns:
                j = data['Current Density'].values
                v = data['Voltage'].values
                group_data.append((j, v, name))

        if not group_data:
            messagebox.showwarning("警告", "没有有效的数据集")
            return

        # 使用plotter模块绘制对比图
        self.ax.clear()
        ax2 = self.ax.twinx()

        for i, (j, v, label) in enumerate(group_data):
            color = colors[i % len(colors)]

            # 电压曲线
            self.ax.plot(j, v,
                        marker='o', markersize=4, markerfacecolor='white',
                        markeredgewidth=0.8, markeredgecolor=color,
                        color=color, lw=1.0, linestyle='-',
                        label=f'{label} (V)')

            # 功率曲线
            power = j * v
            ax2.plot(j, power,
                    marker='s', markersize=3, markerfacecolor='white',
                    markeredgewidth=0.6, markeredgecolor=color,
                    color=color, lw=1.0, linestyle='--',
                    alpha=0.7, label=f'{label} (P)')

        # 设置坐标轴
        self.ax.set_xlabel('Current density / A cm$^{-2}$')
        self.ax.set_ylabel('Voltage / V')
        ax2.set_ylabel('Power density / W cm$^{-2}$')

        # 图例
        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2, loc='best',
                      frameon=False, fontsize=8)

        self.canvas.draw()
        self.status_bar.config(text=f"已对比 {len(group_data)} 组数据")

    def simple_fit(self):
        """简单曲线拟合"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先选择数据集")
            return

        if 'Current Density' not in self.current_data.columns or 'Voltage' not in self.current_data.columns:
            messagebox.showerror("错误", "数据缺少电流密度或电压列")
            return

        current_density = self.current_data['Current Density'].values
        voltage = self.current_data['Voltage'].values

        # 使用fitting模块进行自动拟合
        result = fitting.auto_fit(current_density, voltage)

        # 显示拟合结果
        best_model = result['best_model']
        best_fit = result['best_fit']

        result_text = f"""
曲线拟合结果:
{'='*40}
最佳拟合模型: {best_model}
拟合优度 R²: {best_fit['r_squared']:.6f}

模型参数:
"""
        if best_model == 'linear':
            result_text += f"斜率: {best_fit['slope']:.6f}\n"
            result_text += f"截距: {best_fit['intercept']:.6f}\n"
        elif best_model == 'polynomial':
            result_text += f"阶数: {best_fit['degree']}\n"
            result_text += f"系数: {best_fit['coeffs']}\n"
        elif best_model == 'exponential':
            result_text += f"a: {best_fit['a']:.6f}\n"
            result_text += f"b: {best_fit['b']:.6f}\n"
        elif best_model == 'power':
            result_text += f"a: {best_fit['a']:.6f}\n"
            result_text += f"b: {best_fit['b']:.6f}\n"

        self.show_analysis_detail(result_text)

        # 绘制拟合曲线
        self.ax.clear()
        self.ax.plot(current_density, voltage, 'o', markersize=4,
                    markerfacecolor='white', markeredgewidth=0.8,
                    markeredgecolor=get_color(0, 'npg'),
                    label='Data')

        # 绘制拟合曲线
        x_fit = np.linspace(current_density.min(), current_density.max(), 100)
        if best_model == 'linear':
            y_fit = np.polyval(best_fit['coeffs'], x_fit)
        elif best_model == 'polynomial':
            y_fit = np.polyval(best_fit['coeffs'], x_fit)
        elif best_model == 'exponential':
            y_fit = best_fit['a'] * np.exp(best_fit['b'] * x_fit)
        elif best_model == 'power':
            y_fit = best_fit['a'] * np.power(x_fit, best_fit['b'])
        else:
            y_fit = None

        if y_fit is not None:
            self.ax.plot(x_fit, y_fit, '-', color=get_color(1, 'npg'),
                        lw=2, label=f'Fit ({best_model})')

        self.ax.set_xlabel('Current density / A cm$^{-2}$')
        self.ax.set_ylabel('Voltage / V')
        self.ax.legend(loc='best', frameon=False)
        self.canvas.draw()

    # ============================================================
    # 数据导出
    # ============================================================

    def export_image(self):
        """导出当前图表"""
        if self.fig is None:
            messagebox.showwarning("警告", "没有可导出的图表")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存图片",
            defaultextension=".png",
            filetypes=[
                ("PNG文件", "*.png"),
                ("PDF文件", "*.pdf"),
                ("SVG文件", "*.svg"),
                ("所有文件", "*.*")
            ]
        )

        if file_path:
            try:
                # 使用exporter模块导出
                filename = os.path.splitext(file_path)[0]
                fmt = os.path.splitext(file_path)[1][1:]  # 去掉点号
                save_figure(self.fig, filename, formats=[fmt], dpi=300)
                self.status_bar.config(text=f"图片已保存: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")

    def export_data(self):
        """导出当前数据"""
        if self.current_data is None:
            messagebox.showwarning("警告", "没有可导出的数据")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存数据",
            defaultextension=".csv",
            filetypes=[
                ("CSV文件", "*.csv"),
                ("Excel文件", "*.xlsx"),
                ("所有文件", "*.*")
            ]
        )

        if file_path:
            try:
                # 使用exporter模块导出
                filename = os.path.splitext(file_path)[0]
                ext = os.path.splitext(file_path)[1].lower()

                if ext == '.csv':
                    export_data(self.current_data, filename, formats=['csv'])
                elif ext in ['.xlsx', '.xls']:
                    export_data(self.current_data, filename, formats=['excel'])
                else:
                    export_data(self.current_data, filename, formats=['csv'])

                self.status_bar.config(text=f"数据已保存: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")

    # ============================================================
    # 分析结果管理
    # ============================================================

    def save_analysis_results(self):
        """保存分析结果"""
        if not self.analysis_results:
            messagebox.showwarning("警告", "没有可保存的分析结果")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存分析结果",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")]
        )

        if file_path:
            try:
                # 转换为可序列化格式
                serializable = {}
                for key, value in self.analysis_results.items():
                    serializable[key] = {}
                    for k, v in value.items():
                        if isinstance(v, np.ndarray):
                            serializable[key][k] = v.tolist()
                        elif isinstance(v, (int, float, str, bool)):
                            serializable[key][k] = v
                        elif isinstance(v, tuple):
                            serializable[key][k] = list(v)

                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(serializable, f, indent=2, ensure_ascii=False)

                self.status_bar.config(text=f"分析结果已保存: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")

    def load_analysis_results(self):
        """加载分析结果"""
        file_path = filedialog.askopenfilename(
            title="加载分析结果",
            filetypes=[("JSON文件", "*.json")]
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)

                # 转换numpy数组
                for key, value in loaded.items():
                    for k, v in value.items():
                        if isinstance(v, list) and k in ['current_density', 'voltage', 'power', 'efficiency']:
                            loaded[key][k] = np.array(v)

                self.analysis_results.update(loaded)
                self.status_bar.config(text=f"已加载 {len(loaded)} 个分析结果")
            except Exception as e:
                messagebox.showerror("错误", f"加载失败: {str(e)}")

    def clear_all_data(self):
        """清除所有数据"""
        if messagebox.askyesno("确认", "确定要清除所有数据吗？"):
            self.data_sets.clear()
            self.current_data = None
            self.current_dataset_name = None
            self.analysis_results.clear()
            self.dataset_combo['values'] = []
            self.dataset_combo.set('')
            self.ax.clear()
            self.canvas.draw()
            self.update_params_display()
            self.status_bar.config(text="已清除所有数据")

    def show_about(self):
        """显示关于对话框"""
        messagebox.showinfo("关于",
            "燃料电池数据分析工具 v2.0\n\n"
            "基于模块化架构重构\n\n"
            "模块:\n"
            "- config: 全局样式配置\n"
            "- data_reader: 数据读取\n"
            "- data_processor: 数据处理\n"
            "- plotter: 绘图\n"
            "- exporter: 结果导出"
        )


def main():
    """主函数"""
    root = tk.Tk()
    app = FuelCellAnalyzer(root)
    root.mainloop()


if __name__ == '__main__':
    main()
