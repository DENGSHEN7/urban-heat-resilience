import arcpy
import os

# 确保启用 Spatial Analyst 扩展
arcpy.CheckOutExtension("Spatial")

# 输入栅格文件夹和掩膜文件
input_raster_folder = r"D:\Land use land cover"
mask_shapefile = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb\beijing_area"

# 输出文件夹
output_folder = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC TIF"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 遍历输入文件夹中的所有栅格文件
for raster in os.listdir(input_raster_folder):
    if raster.endswith(('.tif', '.img', '.jpg')):  # 根据需要增加其他栅格格式
        raster_path = os.path.join(input_raster_folder, raster)

        # 定义输出栅格文件名
        output_raster = os.path.join(output_folder, f"extracted_{raster}")

        # 执行按掩膜提取操作
        extracted_raster = arcpy.sa.ExtractByMask(raster_path, mask_shapefile)

        # 保存提取后的栅格
        extracted_raster.save(output_raster)

        print(f"{raster} 提取成功，保存到 {output_raster}")

print("所有栅格数据处理完毕！")

# 释放 Spatial Analyst 扩展
arcpy.CheckInExtension("Spatial")