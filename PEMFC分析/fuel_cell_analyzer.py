import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
import os
from tkinter import simpledialog
import json
import datetime
import pickle

# 配置Nature期刊风格字体
# 英文使用Times New Roman加粗，中文使用宋体加粗
plt.rcParams['font.family'] = ['Times New Roman', 'SimSun', 'serif']
plt.rcParams['font.weight'] = 'bold'
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['xtick.labelsize'] = 11
plt.rcParams['ytick.labelsize'] = 11
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['legend.framealpha'] = 0.8
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100

class FuelCellAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("燃料电池数据分析工具")
        self.root.geometry("1200x800")
        
        # 数据存储
        self.data_sets = {}
        self.current_data = None
        self.analysis_results = {}
        # 操作参数存储
        self.operation_params = {}
        
        # 创建界面
        self.create_widgets()
        
    def create_widgets(self):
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
        analysis_menu.add_command(label="保存分析结果", command=self.save_analysis_results)
        analysis_menu.add_command(label="加载分析结果", command=self.load_analysis_results)
        
        # 主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧控制面板
        control_frame = ttk.LabelFrame(main_frame, text="控制面板")
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        # 数据选择
        ttk.Label(control_frame, text="数据集:").pack(pady=5)
        self.dataset_var = tk.StringVar()
        self.dataset_combo = ttk.Combobox(control_frame, textvariable=self.dataset_var, state="readonly")
        self.dataset_combo.pack(fill=tk.X, padx=5, pady=5)
        self.dataset_combo.bind("<<ComboboxSelected>>", self.on_dataset_select)
        
        # 操作按钮
        ttk.Button(control_frame, text="导入数据", command=self.import_data).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="分析极化曲线", command=self.polarization_analysis).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="多组对比", command=self.compare_multiple).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="简单拟合", command=self.simple_fit).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="导出图片", command=self.export_image).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="导出数据", command=self.export_data).pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        ttk.Button(control_frame, text="保存分析结果", command=self.save_analysis_results).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="加载分析结果", command=self.load_analysis_results).pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(control_frame, text="查看分析历史", command=self.view_analysis_history).pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        ttk.Button(control_frame, text="清除所有数据", command=self.clear_all_data).pack(fill=tk.X, padx=5, pady=5)

        # 操作参数显示面板
        params_frame = ttk.LabelFrame(main_frame, text="操作参数")
        params_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

        # 创建参数显示文本区域
        params_text_frame = ttk.Frame(params_frame)
        params_text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.params_text = tk.Text(params_text_frame, width=35, height=25,
                                    font=('Consolas', 9), wrap=tk.WORD)
        params_scrollbar = ttk.Scrollbar(params_text_frame, orient=tk.VERTICAL,
                                         command=self.params_text.yview)
        self.params_text.configure(yscrollcommand=params_scrollbar.set)

        params_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.params_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 初始化提示信息
        self.params_text.insert(tk.END, "导入数据后将显示\n操作参数信息")
        self.params_text.config(state=tk.DISABLED)

        # 右侧图表区域
        plot_frame = ttk.LabelFrame(main_frame, text="图表区域")
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.fig, self.ax = plt.subplots(figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 状态栏
        self.status_bar = ttk.Label(self.root, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 初始化图表（Nature风格）
        self.initialize_nature_style()
        self.ax.set_xlabel('Current Density (A/cm²)', fontweight='bold')
        self.ax.set_ylabel('Voltage (V)', fontweight='bold')
        self.ax.set_title('燃料电池数据分析', fontweight='bold', fontsize=14)
        self.canvas.draw()
    
    def initialize_nature_style(self):
        """初始化Nature期刊风格的图表设置"""
        # 设置图表样式
        for ax in self.fig.axes:
            ax.spines['top'].set_linewidth(1.2)
            ax.spines['right'].set_linewidth(1.2)
            ax.spines['bottom'].set_linewidth(1.2)
            ax.spines['left'].set_linewidth(1.2)
            ax.tick_params(axis='both', which='major', labelsize=11, width=1.2)
            ax.grid(True, linestyle='-', alpha=0.3, linewidth=0.8, color='gray')
            ax.set_facecolor('white')
        
    def import_data(self):
        """导入数据文件"""
        file_paths = filedialog.askopenfilenames(
            title="选择数据文件",
            filetypes=[("CSV文件", "*.csv"), ("Excel文件", "*.xlsx *.xls"), ("所有文件", "*.*")]
        )
        
        if not file_paths:
            return
            
        for file_path in file_paths:
            try:
                # 根据文件扩展名选择读取方式
                if file_path.endswith('.csv'):
                    data = pd.read_csv(file_path, encoding='utf-8-sig')
                elif file_path.endswith(('.xlsx', '.xls')):
                    data = pd.read_excel(file_path)
                else:
                    messagebox.showwarning("警告", f"不支持的文件格式: {file_path}")
                    continue
                
                # 数据标准化：支持多种列名格式
                data = self.standardize_data(data)
                
                if data is None:
                    continue
                
                # 验证数据质量
                if not self.validate_data(data):
                    continue
                
                # 生成数据集名称
                dataset_name = os.path.splitext(os.path.basename(file_path))[0]
                original_name = dataset_name
                
                # 避免重名
                counter = 1
                while dataset_name in self.data_sets:
                    dataset_name = f"{original_name}_{counter}"
                    counter += 1
                
                # 保存数据集信息
                self.data_sets[dataset_name] = {
                    'data': data,
                    'file_path': file_path,
                    'import_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'data_points': len(data),
                    'columns': list(data.columns)
                }

                # 提取操作参数
                self.operation_params[dataset_name] = self.extract_operation_parameters(data)

                # 更新参数显示
                self.update_params_display()

                # 更新界面
                self.dataset_combo['values'] = list(self.data_sets.keys())
                
                # 如果是第一个数据集，自动选中
                if len(self.data_sets) == 1:
                    self.dataset_combo.set(dataset_name)
                    self.on_dataset_select()
                
                messagebox.showinfo("成功", f"数据集 {dataset_name} 已导入\n数据点数: {len(data)}")
                self.status_bar.config(text=f"成功导入: {dataset_name} ({len(data)} 个数据点)")
                
            except UnicodeDecodeError:
                # 尝试其他编码
                try:
                    data = pd.read_csv(file_path, encoding='gbk')
                    data = self.standardize_data(data)
                    if data is not None and self.validate_data(data):
                        dataset_name = os.path.splitext(os.path.basename(file_path))[0]
                        self.data_sets[dataset_name] = {
                            'data': data,
                            'file_path': file_path,
                            'import_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'data_points': len(data),
                            'columns': list(data.columns)
                        }
                        self.dataset_combo['values'] = list(self.data_sets.keys())
                        messagebox.showinfo("成功", f"数据集 {dataset_name} 已导入")
                except Exception as e:
                    messagebox.showerror("错误", f"文件编码不支持: {file_path}")
                    
            except Exception as e:
                messagebox.showerror("错误", f"导入 {file_path} 时出错:\n{str(e)}")
    
    def standardize_data(self, data):
        """标准化数据列名"""
        # 支持多种列名格式
        column_mapping = {
            # 电流密度列名
            'current': 'Current Density',
            'current density': 'Current Density',
            'i': 'Current Density',
            '电流密度': 'Current Density',
            '电流': 'Current Density',
            # 电压列名
            'voltage': 'Voltage',
            'v': 'Voltage',
            '电压': 'Voltage',
            'cell voltage': 'Voltage',
            'e': 'Voltage',
            # 功率列名
            'power': 'Power Density',
            'power density': 'Power Density',
            'p': 'Power Density',
            '功率': 'Power Density',
            '功率密度': 'Power Density',
        }
        
        # 重命名列（忽略大小写）
        new_columns = {}
        for col in data.columns:
            col_lower = col.lower().strip()
            if col_lower in column_mapping:
                new_columns[col] = column_mapping[col_lower]
        
        if new_columns:
            data = data.rename(columns=new_columns)
        
        # 检查是否包含必要的列
        required_cols = ['Current Density', 'Voltage']
        has_required = [col in data.columns for col in required_cols]
        
        if not any(has_required):
            # 让用户手动选择列
            result = self.manual_column_mapping(data)
            if result:
                return result
            else:
                return None
        
        return data
    
    def validate_data(self, data):
        """验证数据质量"""
        if 'Current Density' not in data.columns or 'Voltage' not in data.columns:
            messagebox.showerror("错误", "数据文件缺少必要的列 (Current Density 和 Voltage)")
            return False
        
        # 检查数据是否为空
        if len(data) == 0:
            messagebox.showerror("错误", "数据文件为空")
            return False
        
        # 检查是否有NaN值
        if data[['Current Density', 'Voltage']].isnull().any().any():
            response = messagebox.askyesno("警告", "数据包含空值，是否删除空值行？")
            if response:
                data.dropna(subset=['Current Density', 'Voltage'], inplace=True)
                if len(data) == 0:
                    messagebox.showerror("错误", "删除空值后数据为空")
                    return False
            else:
                return False
        
        # 检查数值类型
        try:
            pd.to_numeric(data['Current Density'])
            pd.to_numeric(data['Voltage'])
        except Exception as e:
            messagebox.showerror("错误", f"数据格式不正确: {str(e)}")
            return False
        
        # 转换为数值类型
        data['Current Density'] = pd.to_numeric(data['Current Density'])
        data['Voltage'] = pd.to_numeric(data['Voltage'])
        
        # 检查是否有负值（对于燃料电池通常不合理）
        if (data['Current Density'] < 0).any():
            response = messagebox.askyesno("警告", "电流密度包含负值，是否删除？")
            if response:
                data = data[data['Current Density'] >= 0]
        
        return True
    
    def manual_column_mapping(self, data):
        """手动列映射对话框"""
        columns = list(data.columns)
        
        # 创建映射对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("列映射")
        dialog.geometry("400x300")
        
        current_vars = {}
        voltage_vars = {}
        
        # 电流密度选择
        ttk.Label(dialog, text="选择电流密度列:").pack(pady=5)
        current_combo = ttk.Combobox(dialog, values=columns)
        current_combo.pack(pady=5)
        current_combo.current(0)
        
        # 电压选择
        ttk.Label(dialog, text="选择电压列:").pack(pady=5)
        voltage_combo = ttk.Combobox(dialog, values=columns)
        voltage_combo.pack(pady=5)
        voltage_combo.current(1 if len(columns) > 1 else 0)
        
        # 结果变量
        result = {'confirmed': False, 'data': None}
        
        def confirm():
            try:
                col1 = current_combo.get()
                col2 = voltage_combo.get()
                
                if col1 and col2:
                    new_data = data.copy()
                    new_data['Current Density'] = pd.to_numeric(new_data[col1])
                    new_data['Voltage'] = pd.to_numeric(new_data[col2])
                    result['data'] = new_data
                    result['confirmed'] = True
                    dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"无法转换数据: {str(e)}")
        
        def cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        ttk.Button(button_frame, text="确认", command=confirm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=cancel).pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        
        if result['confirmed']:
            return result['data']
        return None
    
    def on_dataset_select(self, event=None):
        """当选择数据集时更新图表"""
        dataset_name = self.dataset_var.get()
        if dataset_name in self.data_sets:
            self.current_data = self.data_sets[dataset_name]['data']
            self.update_plot()
            self.update_params_display()
    
    def update_plot(self):
        """更新图表显示（Nature风格）"""
        if self.current_data is None:
            return

        self.ax.clear()
        self.initialize_nature_style()

        # 绘制数据
        if 'Current Density' in self.current_data.columns and 'Voltage' in self.current_data.columns:
            current_density = self.current_data['Current Density']
            voltage = self.current_data['Voltage']

            # Nature风格：实心圆点，平滑线条
            self.ax.plot(current_density, voltage, 'o-', label='原始数据',
                        markersize=6, linewidth=1.8, markerfacecolor='blue', markeredgecolor='blue')
            self.ax.set_xlabel('Current Density (A/cm²)', fontweight='bold')
            self.ax.set_ylabel('Voltage (V)', fontweight='bold')
            self.ax.set_title(f'极化曲线 - {self.dataset_var.get()}', fontweight='bold', fontsize=14)
            self.ax.legend(loc='best', frameon=True, fancybox=False, shadow=False)

            self.canvas.draw()
    
    def polarization_analysis(self):
        """极化曲线分析 - 增强版"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先选择数据集")
            return
            
        if 'Current Density' in self.current_data.columns and 'Voltage' in self.current_data.columns:
            current_density = self.current_data['Current Density'].values
            voltage = self.current_data['Voltage'].values
            
            # 1. 计算功率密度
            power_density = current_density * voltage
            
            # 2. 找到最大功率密度点
            max_power_idx = np.argmax(power_density)
            max_power = power_density[max_power_idx]
            max_power_current = current_density[max_power_idx]
            max_power_voltage = voltage[max_power_idx]
            
            # 3. 计算Tafel斜率（低电流区域）
            low_current_idx = (current_density > 0.01) & (current_density < 0.5)
            if np.sum(low_current_idx) > 3:
                x_tafel = np.log(current_density[low_current_idx])
                y_tafel = voltage[low_current_idx]
                coeffs_tafel = np.polyfit(x_tafel, y_tafel, 1)
                tafel_slope = coeffs_tafel[0]
            else:
                tafel_slope = None
            
            # 4. 计算高电流区域的斜率（浓差极化）
            high_current_idx = current_density > max_power_current * 0.8
            if np.sum(high_current_idx) > 2:
                x_high = current_density[high_current_idx]
                y_high = voltage[high_current_idx]
                coeffs_high = np.polyfit(x_high, y_high, 1)
                concentration_slope = -coeffs_high[0]
            else:
                concentration_slope = None
            
            # 5. 计算欧姆极化区域的斜率
            mid_current_idx = (current_density > 0.3) & (current_density < max_power_current)
            if np.sum(mid_current_idx) > 2:
                x_mid = current_density[mid_current_idx]
                y_mid = voltage[mid_current_idx]
                coeffs_mid = np.polyfit(x_mid, y_mid, 1)
                ohmic_slope = -coeffs_mid[0]
            else:
                ohmic_slope = None
            
            # 6. 计算效率（假设理论电压为1.23V）
            theoretical_voltage = 1.23
            efficiency = (voltage / theoretical_voltage) * 100
            
            # 7. 计算曲线的关键参数
            open_circuit_voltage = voltage[0] if len(voltage) > 0 else 0
            voltage_drop_rate = (voltage[0] - voltage[-1]) / current_density[-1] if current_density[-1] > 0 else 0
            
            # 8. 生成综合分析结果
            result_text = f"""
极化曲线综合分析结果:
{'='*60}
【基本参数】
开路电压: {open_circuit_voltage:.4f} V
最大功率密度: {max_power:.4f} W/cm²
最大功率电流: {max_power_current:.4f} A/cm²
最大功率电压: {max_power_voltage:.4f} V
结束电压: {voltage[-1]:.4f} V

【极化特性】
电压下降率: {voltage_drop_rate:.4f} V/(A/cm²)
{Tafel斜率: {tafel_slope:.4f} V/decade' if tafel_slope else 'Tafel斜率: 数据不足'}
{欧姆极化斜率: {ohmic_slope:.4f} V/(A/cm²)' if ohmic_slope else '欧姆极化斜率: 数据不足'}
{浓差极化斜率: {concentration_slope:.4f} V/(A/cm²)' if concentration_slope else '浓差极化斜率: 数据不足'}

【效率分析】
平均效率: {np.mean(efficiency):.2f}%
最大效率: {np.max(efficiency):.2f}%
            """
            
            # 显示详细分析窗口
            self.show_analysis_detail(result_text, current_density, voltage, power_density, 
                                      max_power_idx, efficiency)
            
            # 绘制综合分析图表
            self.plot_comprehensive_analysis(current_density, voltage, power_density, 
                                            efficiency, max_power_idx)
            
            # 保存分析结果
            dataset_name = self.dataset_var.get()
            self.analysis_results[dataset_name] = {
                'max_power': max_power,
                'max_power_current': max_power_current,
                'max_power_voltage': max_power_voltage,
                'open_circuit_voltage': open_circuit_voltage,
                'tafel_slope': tafel_slope,
                'ohmic_slope': ohmic_slope,
                'concentration_slope': concentration_slope,
                'voltage_drop_rate': voltage_drop_rate,
                'avg_efficiency': np.mean(efficiency),
                'max_efficiency': np.max(efficiency),
                'analysis_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
    
    def show_analysis_detail(self, result_text, current_density, voltage, power_density, max_power_idx, efficiency):
        """显示详细分析对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("详细分析结果")
        dialog.geometry("700x600")
        
        # 文本显示区域
        text_frame = ttk.Frame(dialog)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=('Consolas', 10))
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        text_widget.insert(tk.END, result_text)
        text_widget.config(state=tk.DISABLED)
        
        # 按钮区域
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="复制到剪贴板", command=lambda: self.copy_to_clipboard(result_text)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def plot_comprehensive_analysis(self, current_density, voltage, power_density, efficiency, max_power_idx):
        """绘制综合分析图表（Nature风格）"""
        self.ax.clear()
        self.initialize_nature_style()

        # 创建双Y轴图表
        ax2 = self.ax.twinx()

        # 应用Nature样式到第二个轴
        ax2.spines['top'].set_linewidth(1.2)
        ax2.spines['right'].set_linewidth(1.2)
        ax2.spines['bottom'].set_linewidth(1.2)
        ax2.spines['left'].set_linewidth(1.2)
        ax2.tick_params(axis='y', labelsize=11, width=1.2)

        # 绘制电压和功率密度（Nature风格）
        line1 = self.ax.plot(current_density, voltage, 'o-', label='Voltage (V)',
                           linewidth=1.8, markersize=6, markerfacecolor='blue', markeredgecolor='blue')
        line2 = ax2.plot(current_density, power_density, 's-', label='Power Density (W/cm²)',
                        linewidth=1.8, markersize=6, markerfacecolor='red', markeredgecolor='red')

        # 标记最大功率点
        self.ax.axvline(x=current_density[max_power_idx], color='green', linestyle='--', alpha=0.6, linewidth=1.5)
        self.ax.plot(current_density[max_power_idx], voltage[max_power_idx], '*',
                    markersize=18, markerfacecolor='green', markeredgecolor='green', zorder=5)

        # 设置坐标轴
        self.ax.set_xlabel('Current Density (A/cm²)', fontweight='bold')
        self.ax.set_ylabel('Voltage (V)', color='blue', fontweight='bold')
        ax2.set_ylabel('Power Density (W/cm²)', color='red', fontweight='bold')

        # 设置颜色
        self.ax.tick_params(axis='y', labelcolor='blue', labelsize=11, width=1.2)
        ax2.tick_params(axis='y', labelcolor='red', labelsize=11, width=1.2)
        self.ax.tick_params(axis='x', labelsize=11, width=1.2)

        # 标题和网格
        self.ax.set_title(f'Polarization Curve and Power Density - {self.dataset_var.get()}',
                         fontweight='bold', fontsize=14)

        # 合并图例
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        self.ax.legend(lines, labels, loc='best', fontsize=10, frameon=True, fancybox=False, shadow=False)

        self.canvas.draw()
    
    def compare_multiple(self):
        """多组数据对比 - 增强版"""
        if len(self.data_sets) < 2:
            messagebox.showwarning("警告", "至少需要2个数据集进行对比")
            return
            
        # 创建对比对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("多组数据对比")
        dialog.geometry("500x300")
        
        ttk.Label(dialog, text="选择对比类型:").pack(pady=10)
        
        compare_type = tk.StringVar(value="voltage")
        
        ttk.Radiobutton(dialog, text="电压-电流密度曲线", variable=compare_type, value="voltage").pack(anchor=tk.W, padx=20, pady=5)
        ttk.Radiobutton(dialog, text="功率密度-电流密度曲线", variable=compare_type, value="power").pack(anchor=tk.W, padx=20, pady=5)
        ttk.Radiobutton(dialog, text="效率-电流密度曲线", variable=compare_type, value="efficiency").pack(anchor=tk.W, padx=20, pady=5)
        
        confirmed = [False]
        
        def on_confirm():
            confirmed[0] = True
            dialog.destroy()
        
        def on_cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        ttk.Button(button_frame, text="确认", command=on_confirm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        
        if not confirmed[0]:
            return
        
        # 绘制对比图（Nature风格）
        self.ax.clear()
        self.initialize_nature_style()

        # Nature风格的配色方案（避免过于鲜艳）
        colors = ['#1f77b4', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f']
        markers = ['o', 's', '^', 'D', '*', '+', 'x']

        for i, (name, dataset) in enumerate(self.data_sets.items()):
            data = dataset['data']
            if 'Current Density' in data.columns and 'Voltage' in data.columns:
                current_density = data['Current Density'].values
                voltage = data['Voltage'].values

                color = colors[i % len(colors)]
                marker = markers[i % len(markers)]

                if compare_type.get() == "voltage":
                    self.ax.plot(current_density, voltage,
                               color=color, marker=marker, linestyle='-',
                               label=name, linewidth=1.8, markersize=6,
                               markerfacecolor=color, markeredgecolor=color)
                    ylabel = 'Voltage (V)'
                elif compare_type.get() == "power":
                    power_density = current_density * voltage
                    self.ax.plot(current_density, power_density,
                               color=color, marker=marker, linestyle='-',
                               label=name, linewidth=1.8, markersize=6,
                               markerfacecolor=color, markeredgecolor=color)
                    ylabel = 'Power Density (W/cm²)'
                elif compare_type.get() == "efficiency":
                    efficiency = (voltage / 1.23) * 100
                    self.ax.plot(current_density, efficiency,
                               color=color, marker=marker, linestyle='-',
                               label=name, linewidth=1.8, markersize=6,
                               markerfacecolor=color, markeredgecolor=color)
                    ylabel = 'Efficiency (%)'

        self.ax.set_xlabel('Current Density (A/cm²)', fontweight='bold')
        self.ax.set_ylabel(ylabel, fontweight='bold')
        self.ax.set_title(f'Multiple Dataset Comparison - {compare_type.get()}',
                         fontweight='bold', fontsize=14)
        self.ax.legend(loc='best', fontsize=10, frameon=True, fancybox=False, shadow=False)

        self.canvas.draw()
    
    def simple_fit(self):
        """简单拟合 - 增强版"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先选择数据集")
            return
            
        if 'Current Density' in self.current_data.columns and 'Voltage' in self.current_data.columns:
            current_density = self.current_data['Current Density'].values
            voltage = self.current_data['Voltage'].values
            
            # 创建拟合选项对话框
            dialog = tk.Toplevel(self.root)
            dialog.title("拟合选项")
            dialog.geometry("400x450")
            
            ttk.Label(dialog, text="选择拟合区域:", font=('Arial', 10, 'bold')).pack(pady=10)
            
            fit_region = tk.StringVar(value="high_current")
            ttk.Radiobutton(dialog, text="高电流区域 (>0.5 A/cm²)", variable=fit_region, value="high_current").pack(anchor=tk.W, padx=20, pady=5)
            ttk.Radiobutton(dialog, text="欧姆极化区域 (0.3-0.8 A/cm²)", variable=fit_region, value="ohmic").pack(anchor=tk.W, padx=20, pady=5)
            ttk.Radiobutton(dialog, text="全数据范围", variable=fit_region, value="all").pack(anchor=tk.W, padx=20, pady=5)
            ttk.Radiobutton(dialog, text="自定义范围", variable=fit_region, value="custom").pack(anchor=tk.W, padx=20, pady=5)
            
            # 自定义范围输入
            custom_frame = ttk.Frame(dialog)
            custom_frame.pack(pady=10)
            ttk.Label(custom_frame, text="最小电流:").grid(row=0, column=0, padx=5)
            min_current = ttk.Entry(custom_frame, width=10)
            min_current.grid(row=0, column=1, padx=5)
            min_current.insert(0, "0.3")
            ttk.Label(custom_frame, text="最大电流:").grid(row=0, column=2, padx=5)
            max_current = ttk.Entry(custom_frame, width=10)
            max_current.grid(row=0, column=3, padx=5)
            max_current.insert(0, "1.8")
            
            ttk.Label(dialog, text="选择拟合类型:", font=('Arial', 10, 'bold')).pack(pady=10)
            
            fit_type = tk.StringVar(value="linear")
            ttk.Radiobutton(dialog, text="线性拟合 (一次多项式)", variable=fit_type, value="linear").pack(anchor=tk.W, padx=20, pady=5)
            ttk.Radiobutton(dialog, text="二次多项式拟合", variable=fit_type, value="quadratic").pack(anchor=tk.W, padx=20, pady=5)
            ttk.Radiobutton(dialog, text="指数拟合", variable=fit_type, value="exponential").pack(anchor=tk.W, padx=20, pady=5)
            
            confirmed = [False]
            result = {'region': 'high_current', 'type': 'linear', 'min': 0.3, 'max': 1.8}
            
            def on_confirm():
                try:
                    result['region'] = fit_region.get()
                    result['type'] = fit_type.get()
                    if fit_region.get() == 'custom':
                        result['min'] = float(min_current.get())
                        result['max'] = float(max_current.get())
                    confirmed[0] = True
                    dialog.destroy()
                except ValueError:
                    messagebox.showerror("错误", "请输入有效的数值")
            
            def on_cancel():
                dialog.destroy()
            
            button_frame = ttk.Frame(dialog)
            button_frame.pack(pady=20)
            ttk.Button(button_frame, text="确认", command=on_confirm).pack(side=tk.LEFT, padx=5)
            ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=5)
            
            self.root.wait_window(dialog)
            
            if not confirmed[0]:
                return
            
            # 根据选择确定拟合数据
            if result['region'] == 'high_current':
                fit_idx = current_density > 0.5
            elif result['region'] == 'ohmic':
                fit_idx = (current_density >= 0.3) & (current_density <= 0.8)
            elif result['region'] == 'all':
                fit_idx = np.ones(len(current_density), dtype=bool)
            else:  # custom
                fit_idx = (current_density >= result['min']) & (current_density <= result['max'])
            
            x_fit = current_density[fit_idx]
            y_fit = voltage[fit_idx]
            
            if np.sum(fit_idx) < 3:
                messagebox.showwarning("警告", "选定区域数据点不足，无法进行拟合")
                return
            
            # 执行拟合
            if result['type'] == 'linear':
                coeffs = np.polyfit(x_fit, y_fit, 1)
                fit_line = np.poly1d(coeffs)
                slope, intercept = coeffs
                fit_text = f"线性拟合\nV = {-slope:.4f} * I + {intercept:.4f}\n斜率: {-slope:.4f} V/(A/cm²)"
                r_squared = self.calculate_r_squared(y_fit, fit_line(x_fit))
                
            elif result['type'] == 'quadratic':
                coeffs = np.polyfit(x_fit, y_fit, 2)
                fit_line = np.poly1d(coeffs)
                fit_text = f"二次拟合\nV = {coeffs[0]:.4f} I² + {coeffs[1]:.4f} I + {coeffs[2]:.4f}"
                r_squared = self.calculate_r_squared(y_fit, fit_line(x_fit))
                
            elif result['type'] == 'exponential':
                # 指数拟合：y = a * exp(b * x)
                try:
                    log_y = np.log(y_fit)
                    coeffs_exp = np.polyfit(x_fit, log_y, 1)
                    a = np.exp(coeffs_exp[1])
                    b = coeffs_exp[0]
                    fit_line = lambda x: a * np.exp(b * x)
                    fit_text = f"指数拟合\nV = {a:.4f} * exp({b:.4f} * I)"
                    r_squared = self.calculate_r_squared(y_fit, fit_line(x_fit))
                except:
                    messagebox.showerror("错误", "指数拟合失败，请使用其他拟合类型")
                    return
            
            # 绘制拟合结果
            self.ax.clear()
            self.ax.plot(current_density, voltage, 'o-', label='原始数据', linewidth=2, markersize=6)
            
            # 绘制拟合线（使用原始数据范围）
            if result['type'] == 'exponential':
                x_plot = np.linspace(min(current_density), max(current_density), 100)
                self.ax.plot(x_plot, fit_line(x_plot), 'r--', label=f'拟合曲线', linewidth=2)
            else:
                self.ax.plot(current_density, fit_line(current_density), 'r--', 
                           label=f'拟合曲线 (R²={r_squared:.4f})', linewidth=2)
            
            # 标记拟合区域
            self.ax.axvspan(min(x_fit), max(x_fit), alpha=0.2, color='yellow', label='拟合区域')
            
            # 显示拟合参数
            self.ax.text(0.02, 0.98, fit_text, transform=self.ax.transAxes, 
                       verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7),
                       fontsize=9)
            
            self.ax.set_xlabel('Current Density (A/cm²)', fontsize=11, fontweight='bold')
            self.ax.set_ylabel('Voltage (V)', fontsize=11, fontweight='bold')
            self.ax.set_title(f'曲线拟合 - {self.dataset_var.get()}', fontsize=12, fontweight='bold')
            self.ax.grid(True, linestyle='--', alpha=0.7)
            self.ax.legend(loc='best', fontsize=9)
            
            self.canvas.draw()
    
    def calculate_r_squared(self, y_true, y_pred):
        """计算R²值"""
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        if ss_tot == 0:
            return 0
        return 1 - (ss_res / ss_tot)
    
    def save_analysis_results(self):
        """保存分析结果"""
        if not self.analysis_results:
            messagebox.showwarning("警告", "没有可保存的分析结果")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".fca",
            filetypes=[("燃料电池分析文件", "*.fca"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                save_data = {
                    'data_sets': {},
                    'analysis_results': self.analysis_results,
                    'save_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'version': '1.0'
                }
                
                # 保存数据集信息（不保存原始数据以节省空间）
                for name, dataset in self.data_sets.items():
                    save_data['data_sets'][name] = {
                        'file_path': dataset['file_path'],
                        'import_time': dataset['import_time'],
                        'data_points': dataset['data_points'],
                        'columns': dataset['columns']
                    }
                
                with open(file_path, 'wb') as f:
                    pickle.dump(save_data, f)
                
                messagebox.showinfo("成功", f"分析结果已保存到:\n{file_path}\n\n包含 {len(self.data_sets)} 个数据集和 {len(self.analysis_results)} 个分析结果")
                self.status_bar.config(text=f"已保存分析结果: {file_path}")
                
            except Exception as e:
                messagebox.showerror("错误", f"保存分析结果时出错:\n{str(e)}")
    
    def load_analysis_results(self):
        """加载分析结果"""
        file_path = filedialog.askopenfilename(
            title="选择分析结果文件",
            filetypes=[("燃料电池分析文件", "*.fca"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'rb') as f:
                save_data = pickle.load(f)
            
            # 加载分析结果
            self.analysis_results = save_data.get('analysis_results', {})
            
            # 提示用户重新导入数据
            data_sets_info = save_data.get('data_sets', {})
            
            info_text = f"""
分析结果加载成功!
{'='*50}
保存时间: {save_data.get('save_time', '未知')}
版本: {save_data.get('version', '未知')}

已加载 {len(self.analysis_results)} 个分析结果

注意: 需要重新导入原始数据文件才能使用。
原始数据文件信息:
            """
            
            for name, info in data_sets_info.items():
                info_text += f"\n- {name}\n  文件: {info['file_path']}\n  数据点: {info['data_points']}\n  导入时间: {info['import_time']}"
            
            messagebox.showinfo("加载成功", info_text)
            self.status_bar.config(text=f"已加载分析结果: {file_path}")
            
            # 更新数据集下拉框（显示历史数据集名称）
            self.dataset_combo['values'] = list(data_sets_info.keys())
            
        except Exception as e:
            messagebox.showerror("错误", f"加载分析结果时出错:\n{str(e)}")
    
    def view_analysis_history(self):
        """查看分析历史"""
        if not self.analysis_results:
            messagebox.showinfo("提示", "暂无分析历史记录")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("分析历史")
        dialog.geometry("800x600")
        
        # 创建表格
        tree_frame = ttk.Frame(dialog)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('数据集', '最大功率', '最大功率电流', '开路电压', '分析时间')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        
        tree.heading('数据集', text='数据集')
        tree.heading('最大功率', text='最大功率\n(W/cm²)')
        tree.heading('最大功率电流', text='最大功率电流\n(A/cm²)')
        tree.heading('开路电压', text='开路电压\n(V)')
        tree.heading('分析时间', text='分析时间')
        
        tree.column('数据集', width=150)
        tree.column('最大功率', width=100)
        tree.column('最大功率电流', width=100)
        tree.column('开路电压', width=100)
        tree.column('分析时间', width=180)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 填充数据
        for name, result in self.analysis_results.items():
            tree.insert('', tk.END, values=(
                name,
                f"{result.get('max_power', 0):.4f}",
                f"{result.get('max_power_current', 0):.4f}",
                f"{result.get('open_circuit_voltage', 0):.4f}",
                result.get('analysis_time', '未知')
            ))
        
        # 按钮区域
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def on_export_history():
            """导出历史记录"""
            if tree.get_children():
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("CSV文件", "*.csv"), ("Excel文件", "*.xlsx")]
                )
                
                if file_path:
                    try:
                        history_data = []
                        for item in tree.get_children():
                            history_data.append(tree.item(item)['values'])
                        
                        df = pd.DataFrame(history_data, columns=columns)
                        
                        if file_path.endswith('.csv'):
                            df.to_csv(file_path, index=False, encoding='utf-8-sig')
                        else:
                            df.to_excel(file_path, index=False)
                        
                        messagebox.showinfo("成功", f"历史记录已导出到:\n{file_path}")
                    except Exception as e:
                        messagebox.showerror("错误", f"导出历史记录时出错:\n{str(e)}")
        
        ttk.Button(button_frame, text="导出历史记录", command=on_export_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def clear_all_data(self):
        """清除所有数据"""
        if messagebox.askyesno("确认", "确定要清除所有数据和分析结果吗？"):
            self.data_sets.clear()
            self.analysis_results.clear()
            self.current_data = None
            self.dataset_combo['values'] = []
            self.dataset_combo.set('')
            self.ax.clear()
            self.canvas.draw()
            self.status_bar.config(text="已清除所有数据")
            messagebox.showinfo("成功", "所有数据已清除")
    
    def copy_to_clipboard(self, text):
        """复制文本到剪贴板"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        messagebox.showinfo("成功", "已复制到剪贴板")
    
    def export_image(self):
        """导出图片 - 增强版"""
        if not self.ax.get_lines():
            messagebox.showwarning("警告", "没有可导出的图表")
            return
            
        # 创建导出选项对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("导出图片选项")
        dialog.geometry("400x350")
        
        # 文件格式
        ttk.Label(dialog, text="文件格式:", font=('Arial', 10, 'bold')).pack(pady=10)
        format_var = tk.StringVar(value="png")
        ttk.Radiobutton(dialog, text="PNG图片", variable=format_var, value="png").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(dialog, text="PDF文档", variable=format_var, value="pdf").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(dialog, text="SVG矢量图", variable=format_var, value="svg").pack(anchor=tk.W, padx=20)
        
        # DPI设置
        ttk.Label(dialog, text="分辨率 (DPI):", font=('Arial', 10, 'bold')).pack(pady=10)
        dpi_var = tk.StringVar(value="300")
        dpi_frame = ttk.Frame(dialog)
        dpi_frame.pack()
        ttk.Radiobutton(dpi_frame, text="150 (普通)", variable=dpi_var, value="150").pack(anchor=tk.W)
        ttk.Radiobutton(dpi_frame, text="300 (高质量)", variable=dpi_var, value="300").pack(anchor=tk.W)
        ttk.Radiobutton(dpi_frame, text="600 (超高质量)", variable=dpi_var, value="600").pack(anchor=tk.W)
        
        # 图表大小
        ttk.Label(dialog, text="图表尺寸:", font=('Arial', 10, 'bold')).pack(pady=10)
        size_var = tk.StringVar(value="10x6")
        size_frame = ttk.Frame(dialog)
        size_frame.pack()
        ttk.Radiobutton(size_frame, text="8x6", variable=size_var, value="8x6").pack(anchor=tk.W)
        ttk.Radiobutton(size_frame, text="10x6 (默认)", variable=size_var, value="10x6").pack(anchor=tk.W)
        ttk.Radiobutton(size_frame, text="12x8 (大图)", variable=size_var, value="12x8").pack(anchor=tk.W)
        
        confirmed = [False]
        result = {'format': 'png', 'dpi': 300, 'size': (10, 6)}
        
        def on_confirm():
            result['format'] = format_var.get()
            result['dpi'] = int(dpi_var.get())
            size = size_var.get().split('x')
            result['size'] = (int(size[0]), int(size[1]))
            confirmed[0] = True
            dialog.destroy()
        
        def on_cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        ttk.Button(button_frame, text="确认", command=on_confirm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        
        if not confirmed[0]:
            return
        
        # 选择保存路径
        file_path = filedialog.asksaveasfilename(
            defaultextension=f".{result['format']}",
            filetypes=[(f"{result['format'].upper()}文件", f"*.{result['format']}"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                # 临时设置图表大小
                old_size = self.fig.get_size_inches()
                self.fig.set_size_inches(result['size'])
                
                self.fig.savefig(file_path, dpi=result['dpi'], bbox_inches='tight')
                
                # 恢复原始大小
                self.fig.set_size_inches(old_size)
                
                messagebox.showinfo("成功", f"图片已保存到:\n{file_path}\n\n格式: {result['format'].upper()}\nDPI: {result['dpi']}\n尺寸: {result['size'][0]}x{result['size'][1]}")
                self.status_bar.config(text=f"已导出图片: {file_path}")
                
            except Exception as e:
                messagebox.showerror("错误", f"导出图片时出错:\n{str(e)}")
    
    def export_data(self):
        """导出数据 - 增强版"""
        if self.current_data is None:
            messagebox.showwarning("警告", "请先选择数据集")
            return
        
        # 创建导出选项对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("导出数据选项")
        dialog.geometry("450x400")
        
        ttk.Label(dialog, text="导出内容:", font=('Arial', 10, 'bold')).pack(pady=10)
        
        export_options = {
            'raw_data': tk.BooleanVar(value=True),
            'power_density': tk.BooleanVar(value=True),
            'efficiency': tk.BooleanVar(value=False),
            'analysis_results': tk.BooleanVar(value=False)
        }
        
        ttk.Checkbutton(dialog, text="原始数据 (Current Density, Voltage)", variable=export_options['raw_data']).pack(anchor=tk.W, padx=20, pady=5)
        ttk.Checkbutton(dialog, text="功率密度数据", variable=export_options['power_density']).pack(anchor=tk.W, padx=20, pady=5)
        ttk.Checkbutton(dialog, text="效率数据 (%)", variable=export_options['efficiency']).pack(anchor=tk.W, padx=20, pady=5)
        ttk.Checkbutton(dialog, text="分析结果 (如果可用)", variable=export_options['analysis_results']).pack(anchor=tk.W, padx=20, pady=5)
        
        ttk.Label(dialog, text="文件格式:", font=('Arial', 10, 'bold')).pack(pady=10)
        format_var = tk.StringVar(value="csv")
        ttk.Radiobutton(dialog, text="CSV文件 (逗号分隔)", variable=format_var, value="csv").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(dialog, text="Excel文件 (.xlsx)", variable=format_var, value="xlsx").pack(anchor=tk.W, padx=20)
        
        confirmed = [False]
        result = {'options': {}, 'format': 'csv'}
        
        def on_confirm():
            result['options'] = {k: v.get() for k, v in export_options.items()}
            result['format'] = format_var.get()
            confirmed[0] = True
            dialog.destroy()
        
        def on_cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        ttk.Button(button_frame, text="确认", command=on_confirm).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        
        if not confirmed[0]:
            return
        
        # 准备导出数据
        export_data = self.current_data.copy()
        
        # 添加计算列
        if export_options['power_density'].get():
            export_data['Power Density'] = export_data['Current Density'] * export_data['Voltage']
        
        if export_options['efficiency'].get():
            export_data['Efficiency (%)'] = (export_data['Voltage'] / 1.23) * 100
        
        # 选择保存路径
        file_path = filedialog.asksaveasfilename(
            defaultextension=f".{result['format']}",
            filetypes=[(f"{result['format'].upper()}文件", f"*.{result['format']}"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                if result['format'] == 'csv':
                    export_data.to_csv(file_path, index=False, encoding='utf-8-sig')
                else:
                    export_data.to_excel(file_path, index=False, engine='openpyxl')
                
                # 添加分析结果到单独的工作表（Excel）
                if result['format'] == 'xlsx' and export_options['analysis_results'].get():
                    dataset_name = self.dataset_var.get()
                    if dataset_name in self.analysis_results:
                        import openpyxl
                        wb = openpyxl.load_workbook(file_path)
                        ws = wb.create_sheet("分析结果")
                        
                        # 写入分析结果
                        ws.append(['参数', '值', '分析时间'])
                        for key, value in self.analysis_results[dataset_name].items():
                            if key != 'analysis_time':
                                ws.append([key, value, self.analysis_results[dataset_name].get('analysis_time', '')])
                        
                        wb.save(file_path)
                
                messagebox.showinfo("成功", f"数据已保存到:\n{file_path}\n\n导出内容: {len(export_data)}行 x {len(export_data.columns)}列")
                self.status_bar.config(text=f"已导出数据: {file_path}")
                
            except Exception as e:
                messagebox.showerror("错误", f"导出数据时出错:\n{str(e)}")

    def extract_operation_parameters(self, data):
        """提取操作参数"""
        # 定义参数映射规则（CSV列名 -> 显示名称）
        param_mapping = {
            # 温度参数
            '电堆温度': ('电堆温度', '℃'),
            '阳极电堆进口温度': ('阳极进口温度', '℃'),
            '阳极电堆出口温度': ('阳极出口温度', '℃'),
            '阴极电堆进口温度': ('阴极进口温度', '℃'),
            '阴极电堆出口温度': ('阴极出口温度', '℃'),
            '阳极露点温度': ('阳极露点温度', '℃'),
            '阴极露点温度': ('阴极露点温度', '℃'),
            '水冷电堆进口温度': ('冷却液进口温度', '℃'),
            '水冷电堆出口温度': ('冷却液出口温度', '℃'),
            '环境仓温度': ('环境温度', '℃'),

            # 压力参数
            '电堆阳极进口压力_PV': ('阳极进口压力', 'kPa'),
            '电堆阳极出口压力_PV': ('阳极出口压力', 'kPa'),
            '电堆阴极进口压力_PV': ('阴极进口压力', 'kPa'),
            '电堆阴极出口压力_PV': ('阴极出口压力', 'kPa'),
            '电堆水冷进口压力_PV': ('冷却液进口压力', 'kPa'),
            '电堆水冷出口压力_PV': ('冷却液出口压力', 'kPa'),

            # 流量参数
            '氢气流量': ('氢气流量', 'SLPM'),
            '空气流量': ('空气流量', 'SLPM'),
            '冷却液流量': ('冷却液流量', 'L/min'),

            # 电气参数
            '电流': ('电流', 'A'),
            '电压': ('电压', 'V'),
            '功率': ('功率', 'W'),

            # 环境参数
            '环境仓湿度': ('环境湿度', '%'),

            # 阻抗参数
            '阻抗仪电阻': ('内阻', 'mΩ'),
            '阻抗仪电压': ('阻抗电压', 'mV'),

            # 时间参数
            '采集时间': ('采集时间', 's'),
        }

        operation_params = {}
        columns = data.columns.tolist()

        for col in columns:
            # 精确匹配
            if col in param_mapping:
                display_name, unit = param_mapping[col]
                values = pd.to_numeric(data[col], errors='coerce').dropna()
                if len(values) > 0:
                    operation_params[display_name] = {
                        'unit': unit,
                        'min': values.min(),
                        'max': values.max(),
                        'mean': values.mean(),
                        'std': values.std() if len(values) > 1 else 0
                    }

        return operation_params

    def update_params_display(self):
        """更新操作参数显示"""
        self.params_text.config(state=tk.NORMAL)
        self.params_text.delete(1.0, tk.END)

        dataset_name = self.dataset_var.get()
        if dataset_name and dataset_name in self.operation_params:
            params = self.operation_params[dataset_name]

            # 按类别分组显示
            category_order = [
                ('电堆温度', '温度参数'),
                ('电流', '电气参数'),
                ('氢气流量', '气体流量'),
                ('阳极进口压力', '压力参数'),
                ('环境湿度', '环境参数'),
                ('冷却液流量', '冷却系统'),
                ('内阻', '阻抗参数'),
                ('采集时间', '其他参数'),
            ]

            # 优先显示的参数（按顺序）
            priority_params = []
            shown = set()

            for key, category in category_order:
                for param_name in params:
                    if param_name not in shown and key in param_name:
                        priority_params.append((param_name, category))
                        shown.add(param_name)

            # 添加其他参数
            for param_name in params:
                if param_name not in shown:
                    priority_params.append((param_name, '其他参数'))

            # 显示参数
            current_category = ""
            for param_name, category in priority_params:
                if category != current_category:
                    current_category = category
                    self.params_text.insert(tk.END, f"\n【{category}】\n")

                p = params[param_name]
                self.params_text.insert(tk.END, f"{param_name}:\n")
                self.params_text.insert(tk.END, f"  最大值: {p['max']:.3f} {p['unit']}\n")
                self.params_text.insert(tk.END, f"  最小值: {p['min']:.3f} {p['unit']}\n")
                self.params_text.insert(tk.END, f"  平均值: {p['mean']:.3f} {p['unit']}\n")
        else:
            self.params_text.insert(tk.END, "导入数据后将显示\n操作参数信息")

        self.params_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = FuelCellAnalyzer(root)
    root.mainloop()