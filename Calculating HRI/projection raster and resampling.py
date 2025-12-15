# 先进行投影栅格操作，投影到32650的坐标系，然后进行重采样操作，得到分辨率1km的栅格数据

import arcpy
import os

# 定义输入和输出文件夹路径
input_folder = "D:\\ArcGIS Pro\\PROJECT\\BEIJING CITY NEW\\Tiff File 2023_07\\"
output_folder = "D:\\ArcGIS Pro\\PROJECT\\BEIJING CITY NEW\\Tiff File 2023_07 Resample\\"

# 确保输出文件夹存在
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 设置 arcpy 环境变量
arcpy.env.workspace = input_folder
arcpy.env.outputCoordinateSystem = arcpy.SpatialReference(32650)  # 正确设置输出坐标系

# 获取输入文件夹中的所有栅格文件
raster_files = arcpy.ListRasters("*.tif")  # 只列出 TIFF 文件

# 遍历所有栅格文件
for raster in raster_files:
    try:
        # 获取栅格的完整路径
        raster_path = os.path.join(arcpy.env.workspace, raster)

        # 设置重采样栅格的输出路径
        output_resampled_path = os.path.join(output_folder, raster) + "_resampled.tif"

        # 投影并重采样栅格
        # 投影操作不保存结果，而是直接作为重采样操作的输入
        arcpy.ProjectRaster_management(
            in_raster=raster_path,
            out_raster=arcpy.env.scratchFolder + "\\" + raster,  # 使用临时文件夹存放投影结果
            out_coor_system=arcpy.env.outputCoordinateSystem,
            resampling_type="NEAREST"
        )

        # 重采样操作，使用投影后的栅格数据作为输入
        cell_size = "1000 1000"  # 像元大小字符串格式
        arcpy.Resample_management(
            in_raster=arcpy.env.scratchFolder + "\\" + raster,
            out_raster=output_resampled_path,
            cell_size=cell_size,
            resampling_type="BILINEAR"
        )

    except arcpy.ExecuteError:
        print(f"执行过程中发生错误: {arcpy.GetMessages(2)}")
    except Exception as e:
        print(f"处理栅格 {raster} 时发生错误: {e}")

    # 清理临时文件夹中的投影结果
    try:
        os.remove(arcpy.env.scratchFolder + "\\" + raster)
    except OSError as e:
        print(f"删除临时文件 {raster} 时发生错误: {e}")

print("栅格处理完成。")