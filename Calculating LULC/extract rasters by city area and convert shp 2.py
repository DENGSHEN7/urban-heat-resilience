import arcpy
import os

# 输入栅格文件夹
input_raster_folder = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC TIF"

# 输出文件夹
output_folder = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC SHP"
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 遍历输入文件夹中的所有栅格文件
for raster in os.listdir(input_raster_folder):
    if raster.endswith(('.tif', '.img', '.jpg')):  # 根据需要增加其他栅格格式
        raster_path = os.path.join(input_raster_folder, raster)

        # 定义输出面要素文件路径
        output_polygon = os.path.join(output_folder, f"{os.path.splitext(raster)[0]}_polygon.shp")

        # 执行栅格转面操作
        arcpy.conversion.RasterToPolygon(
            in_raster=raster_path,
            out_polygon_features=output_polygon,
            simplify="NO_SIMPLIFY",  # 不简化面
            raster_field="VALUE"
        )

        # 定义临时的单部件文件路径
        temp_singlepart_polygon = os.path.join(output_folder, f"{os.path.splitext(raster)[0]}_singlepart_polygon.shp")

        # 确保不创建多部件要素
        arcpy.management.MultipartToSinglepart(in_features=output_polygon, out_feature_class=temp_singlepart_polygon)

        # 用临时单部件文件替换原始文件
        arcpy.management.Delete(output_polygon)
        arcpy.management.Rename(temp_singlepart_polygon, output_polygon)

        print(f"{raster} 转换成功，保存到 {output_polygon}")

print("所有栅格数据处理完毕！")