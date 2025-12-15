import netCDF4 as nc
import numpy as np
from datetime import datetime, timedelta

def find_max_temperature(file_path):
    ds = nc.Dataset(file_path, 'r')
    time_var = ds.variables['valid_time']
    temperature_var = ds.variables['t2m']
    latitude_var = ds.variables['latitude']
    longitude_var = ds.variables['longitude']

    time_data = time_var[:]
    time_origin = datetime(1970, 1, 1)
    datetime_index = [time_origin + timedelta(seconds=int(t)) for t in time_data]

    temperature_data = temperature_var[:]
    latitudes = latitude_var[:]
    longitudes = longitude_var[:]

# 这里的经纬度区间要改，选择所研究的城市
    west, east, south, north = 106.0, 107.2, 26.1, 27.4

    max_temp = -np.inf
    max_temp_time = None
    max_temp_lat = None
    max_temp_lon = None

    for t in range(temperature_data.shape[0]):
        for lat_idx, lat in enumerate(latitudes):
            if south <= lat <= north:
                for lon_idx, lon in enumerate(longitudes):
                    if west <= lon <= east:
                        current_temp = temperature_data[t, lat_idx, lon_idx]
                        if current_temp > max_temp:
                            max_temp = current_temp
                            max_temp_time = datetime_index[t]
                            max_temp_lat = lat
                            max_temp_lon = lon

    ds.close()
    return max_temp, max_temp_time, max_temp_lat, max_temp_lon

# 定义两个文件路径
file_path_july = 'D:\\NetCDF file\\Chinese Cities Study\\2024_07\\data_0.nc'
file_path_august = 'D:\\NetCDF file\\Chinese Cities Study\\2024_08\\data_0.nc'

# 分别找出每个文件的最高温度
max_temp_july, max_temp_time_july, max_temp_lat_july, max_temp_lon_july = find_max_temperature(file_path_july)
max_temp_august, max_temp_time_august, max_temp_lat_august, max_temp_lon_august = find_max_temperature(file_path_august)

# 比较两个文件的最高温度
if max_temp_july > max_temp_august:
    print("July has a higher max temperature than August.")
    print(f"July's max temperature: {max_temp_july}°C on {max_temp_time_july.strftime('%Y-%m-%d %H:%M:%S')}")
else:
    print("August has a higher max temperature than July.")
    print(f"August's max temperature: {max_temp_august}°C on {max_temp_time_august.strftime('%Y-%m-%d %H:%M:%S')}")

# 如果需要，也可以打印出具体的温度值和时间
print(f"July's max temperature: {max_temp_july}°C at ({max_temp_lat_july}, {max_temp_lon_july}) on {max_temp_time_july.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"August's max temperature: {max_temp_august}°C at ({max_temp_lat_august}, {max_temp_lon_august}) on {max_temp_time_august.strftime('%Y-%m-%d %H:%M:%S')}")