import arcpy
import os

def FeatureClassGenerator(workspace, wild_card="", feature_type="", recursive=False):
    with arcpy.EnvManager(workspace=workspace):
        dataset_list = [""]
        if recursive:
            datasets = arcpy.ListDatasets()
            dataset_list.extend(datasets)

        for dataset in dataset_list:
            featureclasses = arcpy.ListFeatureClasses(wild_card, feature_type, dataset)
            for fc in featureclasses:
                yield os.path.join(workspace, dataset, fc), fc

def Model8():  # 模型8

    # 允许覆盖输出
    arcpy.env.overwriteOutput = False

    LULC_SHP = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC SHP"
    fishnet_Clip = r"fishnet_Clip"

    for _1990_shp, 名称 in FeatureClassGenerator(LULC_SHP, "", "", False):

        # 动态生成输出文件名
        输出名称 = f"extracted_{名称}_polygon"
        输出路径 = fr"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC UNION SHP\{输出名称}.shp"

        # 联合操作
        arcpy.analysis.Union(in_features=[(_1990_shp, ""), (fishnet_Clip, "")],
                             out_feature_class=输出路径,
                             join_attributes="ALL",
                             cluster_tolerance="",
                             gaps="GAPS")

if __name__ == '__main__':
    # 全局环境设置
    with arcpy.EnvManager(scratchWorkspace=r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb",
                          workspace=r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb"):
        Model8()