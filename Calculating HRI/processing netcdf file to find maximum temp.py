import netCDF4 as nc
import numpy as np
from datetime import datetime, timedelta

# 打开NetCDF文件
file_path = 'D:\\NetCDF file\\Chinese Cities Study\\1995_07\\data_0.nc'
ds = nc.Dataset(file_path, 'r')

# 读取时间、温度变量
time_var = ds.variables['valid_time']
temperature_var = ds.variables['t2m']
latitude_var = ds.variables['latitude']  # 纬度变量
longitude_var = ds.variables['longitude']  # 经度变量

# 读取时间数据，假设时间单位是"seconds since 1970-01-01 00:00:00"
time_data = time_var[:]
time_origin = datetime(1970, 1, 1)
datetime_index = [time_origin + timedelta(seconds=int(t)) for t in time_data]

# 读取温度数据
temperature_data = temperature_var[:]

# 读取经纬度数据
latitudes = latitude_var[:]
longitudes = longitude_var[:]

# 定义区域的经纬度边界
west, east, south, north = 113.5, 115.5, 37.4, 38.8

# 初始化变量
max_temp = -np.inf
max_temp_time = None
max_temp_lat = None
max_temp_lon = None

# 遍历每个时间点
for t in range(temperature_data.shape[0]):
    for lat_idx, lat in enumerate(latitudes):
        if south <= lat <= north:
            for lon_idx, lon in enumerate(longitudes):
                if west <= lon <= east:
                    # 获取当前点的温度
                    current_temp = temperature_data[t, lat_idx, lon_idx]
                    # 更新最高温度
                    if current_temp > max_temp:
                        max_temp = current_temp
                        max_temp_time = datetime_index[t]
                        max_temp_lat = lat
                        max_temp_lon = lon

# 打印结果
if max_temp_time is not None:
    print(f"Time of highest temperature: {max_temp_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Highest temperature: {max_temp}°C")
    print(f"Latitude: {max_temp_lat}, Longitude: {max_temp_lon}")
else:
    print("No temperature data found within the specified area.")

# 关闭NetCDF文件
ds.close()