import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from sklearn.linear_model import LinearRegression
import numpy as np

# 设置字体为Arial，支持中英文混排
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['axes.unicode_minus'] = False

input_excel = r"D:\科研项目\科研项目\04 Study Ⅳ-城市热韧性-干子刊\paper\Data\Whole\DATA FOR REGRESSION LG.xlsx"  # 请替换为你的Excel路径
output_folder = r"D:\科研项目\科研项目\04 Study Ⅳ-城市热韧性-干子刊\paper\Data\Whole\data figures\linear regression\1 v 1 linear regression"

# 读取Excel数据
df = pd.read_excel(input_excel)

# 设定列索引（根据你的描述）
year_col = df.columns[0]
x_cols = df.columns[2:8]  # 第三到第八列为自变量
y_col = df.columns[8]     # 第九列为因变量

# 自定义每个年份的颜色（浅蓝到浅红）
year_color_map = {
    1990: '#08306B',  # 浅蓝
    1995: '#4292C6',  # 天蓝
    2000: '#C6DBEF',  # 粉蓝
    2005: '#FCBBA1',  # 淡紫
    2010: '#FB6A4A',  # 浅红
    2015: '#EF3B2C',  # 落日红
    2020: '#67000D',  # 浅橙红
}

# 用于保存所有年份的斜率、截距、R²
slopes_all = []

# 每个自变量单独回归
for x_var in x_cols:
    plt.figure(figsize=(6, 6))
    year_list = sorted(df[year_col].unique())

    for year in year_list:
        sub_df = df[df[year_col] == year][[x_var, y_col]].copy()
        sub_df = sub_df.replace(0, np.nan).dropna()  # 去除0和空值

        if len(sub_df) < 2:
            continue

        x = sub_df[[x_var]].values
        y = sub_df[y_col].values

        model = LinearRegression()
        model.fit(x, y)
        y_pred = model.predict(x)
        slope = model.coef_[0]
        intercept = model.intercept_
        r2 = model.score(x, y)

        # 记录回归信息
        slopes_all.append({
            "自变量": x_var,
            "年份": year,
            "斜率": slope,
            "截距": intercept,
            "R2": r2
        })

        # 获取年份颜色
        color = year_color_map.get(year, '#999999')  # 若无匹配则默认灰色

        # 绘图
        plt.scatter(x, y, color=color, label=f'{year} data')
        x_line = np.linspace(x.min(), x.max(), 100).reshape(-1, 1)
        y_line = model.predict(x_line)
        plt.plot(x_line, y_line, color=color, linestyle='--', label=f'{year} fitting (slope={slope:.2f})')

    plt.title(f"x_values {x_var} vs y_values {y_col} fitting")
    plt.xlabel(x_var)
    plt.ylabel(y_col)
    plt.grid(True)
    plt.tight_layout()

    # 图例放图像外右下角
    plt.legend(loc='lower left', bbox_to_anchor=(1.02, 0), borderaxespad=0, fontsize=8)

    # 保存图像
    plt.savefig(os.path.join(output_folder, f"{x_var}_regression.png"), dpi=300, bbox_inches='tight')
    plt.close()

# 保存所有年份回归信息到Excel
slopes_df = pd.DataFrame(slopes_all)
slopes_df.to_excel(os.path.join(output_folder, "各年份回归斜率与R2.xlsx"), index=False)

print("✅ 所有图和结果已保存至：", output_folder)