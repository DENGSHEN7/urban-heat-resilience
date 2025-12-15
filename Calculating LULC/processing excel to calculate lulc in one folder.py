# 提前不要动excel表格里面number的顺序，否则会造成顺序混乱

import pandas as pd
import os

# 设置原始文件夹和目标文件夹的路径
source_folder = r'E:\Heat Resilience Dataset DLR self\erduosiProject\LULC EXCEL FIX'
target_folder = r'E:\Heat Resilience Dataset DLR self\erduosiProject\LULC CACULATING AREAS EXCEL'

# 如果目标文件夹不存在，则创建它
if not os.path.exists(target_folder):
    os.makedirs(target_folder)

# 遍历原始文件夹中的所有文件
for file_name in os.listdir(source_folder):
    # 检查文件是否是Excel文件
    if file_name.endswith('.xlsx'):
        # 构建完整的文件路径
        file_path = os.path.join(source_folder, file_name)

        # 读取Excel文件
        df = pd.read_excel(file_path)

        # 创建一个空的列表来存储每个number的DataFrame
        results = []

        # 遍历每个唯一的number值
        for number in df['number'].unique():
            # 根据number值筛选数据
            group = df[df['number'] == number]

            # 初始化合并区域的面积为0
            merged_area_1 = 0
            merged_area_2 = 0
            merged_area_3 = 0
            merged_area_4 = 0
            merged_area_5 = 0
            merged_area_6 = 0
            merged_area_7 = 0
            merged_area_8 = 0

            # 计算每个gridcode对应的area总和
            if (group['gridcode'] == 1).any():
                merged_area_1 = group[group['gridcode'] == 1]['area'].sum()
            if (group['gridcode'] == 2).any():
                merged_area_2 = group[group['gridcode'] == 2]['area'].sum()
            if (group['gridcode'] == 3).any():
                merged_area_3 = group[group['gridcode'] == 3]['area'].sum()
            if (group['gridcode'] == 4).any():
                merged_area_4 = group[group['gridcode'] == 4]['area'].sum()
            if (group['gridcode'] == 5).any():
                merged_area_5 = group[group['gridcode'] == 5]['area'].sum()
            if (group['gridcode'] == 6).any():
                merged_area_6 = group[group['gridcode'] == 6]['area'].sum()
            if (group['gridcode'] == 7).any():
                merged_area_7 = group[group['gridcode'] == 7]['area'].sum()
            if (group['gridcode'] == 8).any():
                merged_area_8 = group[group['gridcode'] == 8]['area'].sum()

            # 将结果添加到列表中，并添加一个固定的area值
            results.append({
                'number': number,
                'gridcode 1 merged area': merged_area_1,
                'gridcode 2 merged area': merged_area_2,
                'gridcode 3 merged area': merged_area_3,
                'gridcode 4 merged area': merged_area_4,
                'gridcode 5 merged area': merged_area_5,
                'gridcode 6 merged area': merged_area_6,
                'gridcode 7 merged area': merged_area_7,
                'gridcode 8 merged area': merged_area_8,
                'area': 1000000  # 添加固定的area值
            })

        # 将列表转换为DataFrame
        result_df = pd.DataFrame(results)

        # 构建目标文件的路径
        target_file_path = os.path.join(target_folder, 'processed_' + file_name)

        # 保存结果到新的Excel文件
        result_df.to_excel(target_file_path, index=False)