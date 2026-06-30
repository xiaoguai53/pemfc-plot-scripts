import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# 1. 生成模拟实验数据 (基于真实数据特征)
# ==========================================
np.random.seed(2025) # 固定种子保证结果一致

# 模拟时间轴: 0 到 200秒
t = np.linspace(0, 200, 200)

# 模拟内阻数据 (均值 112.5 mΩ·cm²，模拟真实波动)
mean_val = 112.5
noise = np.random.normal(0, 1.2, 200)
data_asr = mean_val + noise

# ==========================================
# 2. 期刊绘图风格设置
# ==========================================
# 设置字体为 Times New Roman
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['mathtext.fontset'] = 'stix' # 公式字体
plt.rcParams['font.size'] = 10 # 适配小尺寸图的字号

# 设置刻度朝内
plt.rcParams['xtick.direction'] = 'in'
plt.rcParams['ytick.direction'] = 'in'

# ==========================================
# 3. 创建画布 (方形，半栏尺寸)
# ==========================================
# 设置为 3.5 x 3.5 英寸 (标准期刊半栏宽度)
fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=300)

# 绘制散点图
ax.scatter(t, data_asr,
           s=10,              # 点的大小
           c='#5B9BD5',       # 浅蓝色
           alpha=0.9,         # 透明度
           edgecolors='none', # 无边框
           label='Experimental Data')

# ==========================================
# 4. 坐标轴与标签设置
# ==========================================
# 设置标签 (使用 "/" 分隔单位)
ax.set_xlabel("Time / s", fontsize=11, fontweight='bold')
ax.set_ylabel("HFR / (m$\Omega \cdot$ cm$^2$)", fontsize=11, fontweight='bold')

# 设置坐标轴范围
ax.set_xlim(0, 200)
# Y轴范围：均值 ± 15
ax.set_ylim(mean_val - 15, mean_val + 15)

# 开启四周边框
ax.spines['top'].set_visible(True)
ax.spines['right'].set_visible(True)
# 设置边框粗细
for spine in ax.spines.values():
    spine.set_linewidth(1.0)

# 开启四面刻度
ax.tick_params(top=True, right=True, which='both', width=1.0, labelsize=10)

# 移除网格
ax.grid(False)

# ==========================================
# 5. 保存与显示
# ==========================================
plt.tight_layout()
# 保存图片
plt.savefig('HFR_Journal_Square.png', dpi=300, bbox_inches='tight')

print("绘图完成！图片已保存为 HFR_Journal_Square.png")
plt.show()