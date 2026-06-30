import sys
import pandas as pd
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QPushButton, QComboBox, QLabel,
                               QFileDialog, QTableWidget, QTableWidgetItem, QMessageBox)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# 预设 Nature/高水平期刊风格的全局参数
plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.5,
    "lines.linewidth": 1.0,
    "lines.markersize": 4,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
})


class SciencePlotter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("极化曲线科研绘图工具 (交互裁剪版)")
        self.setGeometry(100, 100, 1000, 600)

        self.df = None
        self.initUI()

    def initUI(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)

        # ====== 左侧控制面板 ======
        left_panel = QVBoxLayout()

        self.btn_load = QPushButton("导入实验数据 (CSV/Excel)")
        self.btn_load.clicked.connect(self.load_data)
        left_panel.addWidget(self.btn_load)

        # 轴映射选择器
        axis_layout = QHBoxLayout()
        self.cb_x = QComboBox()
        self.cb_y = QComboBox()
        axis_layout.addWidget(QLabel("X轴:"))
        axis_layout.addWidget(self.cb_x)
        axis_layout.addWidget(QLabel("Y轴:"))
        axis_layout.addWidget(self.cb_y)
        left_panel.addLayout(axis_layout)

        self.btn_plot = QPushButton("绘制曲线")
        self.btn_plot.clicked.connect(self.update_plot)
        left_panel.addWidget(self.btn_plot)

        # 数据表格预览
        self.table = QTableWidget()
        left_panel.addWidget(self.table)

        # 提示信息
        self.label_info = QLabel("提示：在右侧图上点击数据点可直接剔除异常点。")
        self.label_info.setStyleSheet("color: #d9534f; font-weight: bold;")
        left_panel.addWidget(self.label_info)

        layout.addLayout(left_panel, stretch=1)

        # ====== 右侧绘图面板 ======
        right_panel = QVBoxLayout()
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)

        right_panel.addWidget(self.toolbar)
        right_panel.addWidget(self.canvas)
        layout.addLayout(right_panel, stretch=2)

        self.ax = self.figure.add_subplot(111)

        # 绑定点击拾取事件 (交互式删除)
        self.canvas.mpl_connect('pick_event', self.on_pick)

    def load_data(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "选择单电池测试数据", "",
                                                   "CSV Files (*.csv);;Excel Files (*.xlsx *.xls);;All Files (*)")
        if file_name:
            try:
                if file_name.endswith('.csv'):
                    self.df = pd.read_csv(file_name)
                else:
                    self.df = pd.read_excel(file_name)

                columns = list(self.df.columns)
                self.cb_x.clear()
                self.cb_y.clear()
                self.cb_x.addItems(columns)
                self.cb_y.addItems(columns)

                # 针对常见数据的智能列推断
                for col in columns:
                    col_lower = str(col).lower()
                    if any(kw in col_lower for kw in ['current', '电流']):
                        self.cb_x.setCurrentText(col)
                    if any(kw in col_lower for kw in ['voltage', '电压', 'potential']):
                        self.cb_y.setCurrentText(col)

                self.update_table()
                self.label_info.setText("数据加载成功！请核对 X/Y 轴后点击 [绘制曲线]。")
                self.label_info.setStyleSheet("color: #5cb85c; font-weight: bold;")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"读取文件失败:\n{str(e)}")

    def update_table(self):
        if self.df is None: return
        self.table.setRowCount(len(self.df))
        self.table.setColumnCount(len(self.df.columns))
        self.table.setHorizontalHeaderLabels(self.df.columns)
        for i in range(len(self.df)):
            for j in range(len(self.df.columns)):
                self.table.setItem(i, j, QTableWidgetItem(str(self.df.iat[i, j])))

    def update_plot(self):
        if self.df is None or self.df.empty: return

        x_col = self.cb_x.currentText()
        y_col = self.cb_y.currentText()

        if not x_col or not y_col: return

        self.ax.clear()

        # 绘制散点和连线，开启 picker=5
        self.line, = self.ax.plot(self.df[x_col], self.df[y_col],
                                  marker='o', linestyle='-', color='#00468B',
                                  markerfacecolor='white', markeredgewidth=0.8,
                                  picker=5, label=f"{y_col} vs {x_col}")

        self.ax.set_xlabel(x_col)
        self.ax.set_ylabel(y_col)
        self.ax.legend(frameon=False)
        self.ax.tick_params(direction='in', top=True, right=True)

        self.figure.tight_layout()
        self.canvas.draw()

    def on_pick(self, event):
        if event.artist != self.line: return
        ind = event.ind[0]
        self.df = self.df.drop(self.df.index[ind]).reset_index(drop=True)
        self.update_table()
        self.update_plot()
        self.label_info.setText(f"已剔除选中数据点 (原索引: {ind})。")
        self.label_info.setStyleSheet("color: #f0ad4e; font-weight: bold;")


# --- 关键的启动入口，请确保顶格写 ---
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = SciencePlotter()
    ex.show()
    sys.exit(app.exec())