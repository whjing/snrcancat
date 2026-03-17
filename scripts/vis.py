#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# 1. 读取原始数据
file_csv_orig = "../cat_my/survey_can.csv"

# 加载数据并丢弃第二行（单位/说明行）
df = pd.read_csv(file_csv_orig)
df = df.drop(0).reset_index(drop=True)

import pandas as pd
import numpy as np
import ast
import pandas as pd
import ast

def parse_sky_range(sky_str):
    if pd.isna(sky_str): 
        return []
    
    # 确保可以解析类似 "(...) & (...)" 的多区块格式
    py_expr = f"[{str(sky_str).replace('&', ',')}]"
    
    try:
        data = ast.literal_eval(py_expr)
    except (ValueError, SyntaxError):
        return []
    
    regions = []
    for l1, l2, b1, b2 in data:
        b_min, b_max = min(b1, b2), max(b1, b2)
        
        # 严格的循环坐标判断：只要 l1 > l2，就说明跨越了银心 (0度)
        if l1 > l2:
            regions.append((l1, 360.0, b_min, b_max))
            regions.append((0.0, l2, b_min, b_max))
        else:
            regions.append((l1, l2, b_min, b_max))
            
    return regions

# 3. 计算覆盖率 (Percentage of full sky)
def calc_coverage(regions):
    total_steradians = 0
    for (l_min, l_max, b_min, b_max) in regions:
        # 将度转换为弧度
        l_rad = np.radians(l_max - l_min)
        b_min_rad = np.radians(b_min)
        b_max_rad = np.radians(b_max)
        # 精确立体角计算： \Delta l * (sin(b_max) - sin(b_min))
        area = l_rad * (np.sin(b_max_rad) - np.sin(b_min_rad))
        total_steradians += area
    
    # 转换为全天百分比
    return (total_steradians / (4 * np.pi)) * 100

# 提取解析后的区域并计算百分比
df['parsed_regions'] = df['sky_range'].apply(parse_sky_range)
df['skycoverage'] = df['parsed_regions'].apply(calc_coverage)

df.sort_values(by='skycoverage', ascending=False, inplace=True)

print("---------------- 清洗后的表格数据预览 ----------------")
display_cols = ['citekey', 'survey', 'sky_range', 'skycoverage']
print(df[display_cols].to_string(index=False, float_format="%.3f"))

# 4. 可视化绘图 (CAR 投影，银道坐标系)
fig, ax = plt.subplots(figsize=(14, 6))

# 设置 X 轴从 180 到 -180，把银心 l=0 放在中间
ax.set_xlim(180, -180)
# 根据数据纬度范围，Y 轴只需显示大概 -20 到 20
ax.set_ylim(-20, 20)

colors = plt.cm.tab10(np.linspace(0, 1, len(df)))

def shift_l(l):
    """将经度映射到图表的 [-180, 180] 区间"""
    return l if l <= 180 else l - 360

for idx, row in df.iterrows():
    color = colors[idx]
    label_added = False
    
    for (l_min, l_max, b_min, b_max) in row['parsed_regions']:
        height = b_max - b_min
        
        # 将天区拆分为适合画图的矩形 (处理跨越 180/-180 边界的情况)
        plot_rects = []
        if l_max <= 180:
            # 完全在左半边 [0, 180]
            plot_rects.append((l_min, l_max - l_min))
        elif l_min >= 180:
            # 完全在右半边 [180, 360]，需映射到负数轴 [-180, 0]
            plot_rects.append((l_min - 360, l_max - l_min))
        else:
            # 跨越了 180 度这个图表边界，必须切成两块画
            plot_rects.append((l_min, 180 - l_min))
            plot_rects.append((-180, l_max - 180))
            
        for x, w in plot_rects:
            label = row['survey'] if not label_added else ""
            label_added = True
            
            rect = patches.Rectangle(
                (x, b_min), w, height,
                linewidth=1.5, edgecolor=color, facecolor=color,
                alpha=0.6, label=label
            )
            ax.add_patch(rect)

# 坐标轴美化和网格
ax.set_xlabel('Galactic Longitude', fontsize=12)
ax.set_ylabel('Galactic Latitude', fontsize=12)
ax.set_title('SNR Candidates from Radio Surveys', fontsize=14, pad=15)

# 设置 X 轴刻度： 180, 150, ..., 0, ..., -180
xticks = np.arange(180, -181, -30)
ax.set_xticks(xticks)
ax.set_xticklabels([str(x if x >= 0 else x + 360) for x in xticks]) # 将负数映射回 360 视角显示
ax.set_yticks(np.arange(-20, 21, 5))

ax.grid(True, linestyle='--', alpha=0.5)
ax.axvline(0, color='black', linewidth=0.8, linestyle='-.') # 标记银心
ax.axhline(0, color='black', linewidth=0.8, linestyle='-.') # 标记银道面

# 图例放在外面
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.02), title="Surveys")

plt.tight_layout()
plt.show()
# %%