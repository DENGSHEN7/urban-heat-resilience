import os
import pandas as pd
from pathlib import Path

def process_excel_file(input_path, output_folder):
    # 读取Excel文件
    df = pd.read_excel(input_path)
    # 步骤1：添加AREA列（第9列）
    df['AREA'] = 1000000

    # 步骤2：添加BUILT UP AREA列（第10列）
    df['BUILT UP AREA'] = df.iloc[:, 4] * df['AREA']  # 第5列是索引4

    # 步骤3：添加SUM OF BUILT AREA列（第11列）
    total_built_area = df['BUILT UP AREA'].sum()
    df['SUM OF BUILT AREA'] = total_built_area

    # 步骤4：添加WEIGHT列（第12列）
    df['WEIGHT (IN BUILT UP)'] = df['BUILT UP AREA'] / df['SUM OF BUILT AREA']

    # 步骤5：添加DISTRIBUTION列（第13列）
    df['DISTRIBUTION IN HEAT RESILIENCE'] = df.iloc[:, 2] * df['WEIGHT (IN BUILT UP)']

    # 步骤6：添加SUM DISTRIBUTION列（第14列）
    total_distribution = df['DISTRIBUTION IN HEAT RESILIENCE'].sum()
    df['SUM DISTRIBUTION'] = ''  # 先创建空列
    df.loc[0, 'SUM DISTRIBUTION'] = total_distribution  # 只在首行填入

    # 步骤7：添加GREEN AREA列（第15列）
    df['GREEN AREA'] = df.iloc[:, 5] * df['AREA']  # 原始第6列

    # 步骤8：添加GREEN AREA总和列（第16列）
    total_green = df['GREEN AREA'].sum()
    df['SUM GREEN AREA'] = ''
    df.loc[0, 'SUM GREEN AREA'] = total_green

    # 步骤9：添加WATER AREA列（第17列）
    df['WATER AREA'] = df.iloc[:, 6] * df['AREA']  # 原始第7列

    # 步骤10：添加WATER AREA总和列（第18列）
    total_water = df['WATER AREA'].sum()
    df['SUM WATER AREA'] = ''
    df.loc[0, 'SUM WATER AREA'] = total_water

    # 确保输出文件夹存在
    Path(output_folder).mkdir(parents=True, exist_ok=True)

    # 保存结果
    output_path = os.path.join(output_folder, os.path.basename(input_path))
    df.to_excel(output_path, index=False)

if __name__ == "__main__":
    # 配置路径
    input_folder = r"E:\Heat Resilience Dataset DLR self\erduosiProject\DATAORDOS"  # 替换为输入文件夹路径
    output_folder = r"E:\Heat Resilience Dataset DLR self\erduosiProject\DATAORDOS_processed"  # 替换为输出文件夹路径

    # 处理所有Excel文件
    for filename in os.listdir(input_folder):
        if filename.endswith(('.xlsx', '.xls')):
            input_path = os.path.join(input_folder, filename)
            process_excel_file(input_path, output_folder)