import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

# 输入文件夹路径
input_folder = r"D:\Python Learning\Mgwr and machine learning\data for figuring\CSV\JIAXING"
# 输出文件夹路径
output_folder = r"D:\Python Learning\Mgwr and machine learning\data for figuring\FIGURE\JIAXING"

# 如果输出文件夹不存在，就新建一个
os.makedirs(output_folder, exist_ok=True)

# 获取所有 CSV 文件
file_list = glob.glob(os.path.join(input_folder, "*.csv"))

# -------------------------------
# 第一步：找全局的 x,y 范围
x_min, x_max, y_min, y_max = float("inf"), float("-inf"), float("inf"), float("-inf")

for file in file_list:
    df = pd.read_csv(file)
    x = df.iloc[:, 0]  # 假设第一列是 x
    y = df.iloc[:, 1]  # 假设第二列是 y
    x_min, x_max = min(x_min, x.min()), max(x_max, x.max())
    y_min, y_max = min(y_min, y.min()), max(y_max, y.max())

# -------------------------------
# 第二步：逐个 CSV 画图并保存
for i, file in enumerate(file_list):
    df = pd.read_csv(file)
    x = df.iloc[:, 0]
    y = df.iloc[:, 1]

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(x, y, color="#87CEEB", alpha=1, edgecolor="k", linewidth=0.2, label="Data")

    # 设置统一坐标范围
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    # 添加 y = x 参考线（黑色虚线）
    min_val = min(x_min, y_min)
    max_val = max(x_max, y_max)
    ax.plot([min_val, max_val], [min_val, max_val],
            color="black", linestyle="--", linewidth=1.2, label="y = x")

    # 设置坐标系为正方形，保证 y=x 直线 45 度
    ax.set_aspect("equal", adjustable="box")

    # 第一个文件显示坐标轴，其余的隐藏坐标轴
    if i == 0:
        ax.set_xlabel("True HRI (K·h)", fontname="Arial")
        ax.set_ylabel("Predicted HRI (K·h)", fontname="Arial")
        ax.legend(prop={"family": "Arial"})
    else:
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel("")
        ax.set_ylabel("")

    # 保存图片
    file_name = os.path.splitext(os.path.basename(file))[0]  # 去掉路径和扩展名
    save_path = os.path.join(output_folder, f"{file_name}.png")
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

print("所有散点图已保存到：", output_folder)