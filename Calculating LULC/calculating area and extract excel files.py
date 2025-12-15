import arcpy
import os

def FeatureClassGenerator(workspace, wild_card, feature_type, recursive=False):
    with arcpy.EnvManager(workspace=workspace):
        dataset_list = [""]

        if recursive:
            datasets = arcpy.ListDatasets()
            if datasets:
                dataset_list.extend(datasets)

        for dataset in dataset_list:
            featureclasses = arcpy.ListFeatureClasses(wild_card, feature_type, dataset)
            for fc in featureclasses:
                yield os.path.join(workspace, dataset, fc), fc

def Model9():  # 模型9

    arcpy.env.overwriteOutput = False

    arcpy.ImportToolbox(r"d:\arcgis pro\Resources\ArcToolbox\toolboxes\Data Management Tools.tbx")
    arcpy.ImportToolbox(r"d:\arcgis pro\Resources\ArcToolbox\toolboxes\Conversion Tools.tbx")
    LULC_UNION_SHP = "D:\\ArcGIS Pro\\PROJECT\\BEIJING CITY NEW\\LULC UNION SHP\\"

    for extracted_fc, fc_name in FeatureClassGenerator(LULC_UNION_SHP, "", "", recursive=False):

        # Process: 计算几何属性 (计算几何属性) (management)
        extracted_fc_with_area = arcpy.management.CalculateGeometryAttributes(
            in_features=extracted_fc,
            geometry_property=[["area", "AREA_GEODESIC"]],
            area_unit="SQUARE_METERS",
            coordinate_system="PROJCS[\"WGS_1984_UTM_Zone_50N\",GEOGCS[\"GCS_WGS_1984\",DATUM[\"D_WGS_1984\",SPHEROID[\"WGS_1984\",6378137.0,298.257223563]],PRIMEM[\"Greenwich\",0.0],UNIT[\"Degree\",0.0174532925199433]],PROJECTION[\"Transverse_Mercator\"],PARAMETER[\"False_Easting\",500000.0],PARAMETER[\"Central_Meridian\",117.0],PARAMETER[\"Scale_Factor\",0.9996],PARAMETER[\"Latitude_Of_Origin\",0.0],UNIT[\"Meter\",1.0]]"
        )[0]

        # Process: 表转 Excel (表转 Excel) (conversion)
        output_excel = fr"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\LULC EXCEL\{fc_name}.xlsx"
        arcpy.conversion.TableToExcel(
            Input_Table=extracted_fc_with_area,
            Output_Excel_File=output_excel,
            Use_field_alias_as_column_header="NAME",
            Use_domain_and_subtype_description="CODE"
        )

if __name__ == '__main__':
    with arcpy.EnvManager(scratchWorkspace=r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb", workspace=r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb"):
        Model9()