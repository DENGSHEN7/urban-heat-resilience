import netCDF4 as nc
import numpy as np
import rasterio
from rasterio.transform import from_origin
from datetime import datetime, timedelta
import os

# 打开NetCDF文件
file_path = 'D:\\NetCDF file\\Chinese Cities Study\\2024_08\\data_0.nc'
ds = nc.Dataset(file_path, 'r')

# 读取时间、温度变量
time_var = ds.variables['valid_time']
temperature_var = ds.variables['t2m']
latitude_var = ds.variables['latitude'][:]  # 获取纬度数据
longitude_var = ds.variables['longitude'][:]  # 获取经度数据

# 读取时间数据，假设时间单位是"seconds since 1970-01-01 00:00:00"
time_data = time_var[:]
time_origin = datetime(1970, 1, 1)
datetime_index = [time_origin + timedelta(seconds=int(t)) for t in time_data]

# 定义区域的经纬度边界，要改
west, east, south, north = 106.0, 107.2, 26.1, 27.4

# 设置感兴趣的时间段，要改
start_time = datetime(2024, 8, 18, 0, 0)  # 开始时间
end_time = datetime(2024, 8, 24, 23, 0)  # 结束时间

# 创建输出文件夹
output_folder = r'D:\ArcGIS Pro\PROJECT\GuiyangProject\Tiff File 2024_08'
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 找到感兴趣的时间索引
time_indices = [i for i, dt in enumerate(datetime_index) if start_time <= dt <= end_time]

# 遍历感兴趣的时间点
for t in time_indices:
    current_time = datetime_index[t]

    # 选择指定区域的温度数据
    lat_mask = (latitude_var >= south) & (latitude_var <= north)
    lon_mask = (longitude_var >= west) & (longitude_var <= east)

    # 使用掩膜选择数据
    sub_temperature_data = temperature_var[t, lat_mask, :]
    sub_temperature_data = sub_temperature_data[:, lon_mask]

    # 提取子集的纬度和经度数据
    sub_latitudes = latitude_var[lat_mask]
    sub_longitudes = longitude_var[lon_mask]

    # 创建栅格数据
    height = sub_temperature_data.shape[0]
    width = sub_temperature_data.shape[1]
    transform = from_origin(sub_longitudes.min(), sub_latitudes.max(), sub_longitudes[1] - sub_longitudes[0],
                            sub_latitudes[0] - sub_latitudes[1])

    # 保存为栅格文件
    output_file = os.path.join(output_folder, f"temperature_{current_time.strftime('%Y%m%d_%H%M%S')}.tif")
    with rasterio.open(
            output_file, 'w', driver='GTiff', height=height, width=width,
            count=1, dtype=sub_temperature_data.dtype,
            crs='+proj=latlong', transform=transform) as dst:
        dst.write(sub_temperature_data, 1)

    print(f"Saved: {output_file}")

# 关闭NetCDF文件
ds.close()