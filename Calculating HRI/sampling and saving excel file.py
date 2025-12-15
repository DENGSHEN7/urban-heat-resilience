# 用渔网的点文件对重采样后的新的168张栅格文件进行采样操作，并将所有的采样结果保存为Excel文件

import arcpy
import os

def Model3(gdb_path, tiff_file_resample, fishnet_label_clip, output_excel_folder):
    # Allow overwriting outputs
    arcpy.env.overwriteOutput = True

    # Ensure output folder exists
    if not os.path.exists(output_excel_folder):
        os.makedirs(output_excel_folder)

    # Iterate through each TIF file in the specified directory
    for file_name in os.listdir(tiff_file_resample):
        if file_name.endswith(".tif"):
            t2m_100_tif_resampled_tif = os.path.join(tiff_file_resample, file_name)

            # Generate valid output names
            base_name = os.path.splitext(file_name)[0]
            base_name = arcpy.ValidateTableName(base_name, gdb_path)  # Ensure valid table name
            sample_output_table = os.path.join(gdb_path, f"Sample_{base_name}")

            try:
                # Process: Sample (sa)
                arcpy.sa.Sample(
                    in_rasters=[t2m_100_tif_resampled_tif],
                    in_location_data=fishnet_label_clip,
                    out_table=sample_output_table,
                    resampling_type="NEAREST",
                    unique_id_field="OBJECTID",
                    process_as_multidimensional="CURRENT_SLICE"
                )

                # Process: Table to Excel (conversion)
                excel_output_path = os.path.join(output_excel_folder, f"{base_name}.xlsx")
                arcpy.conversion.TableToExcel(
                    Input_Table=sample_output_table,
                    Output_Excel_File=excel_output_path,
                    Use_field_alias_as_column_header="NAME",
                    Use_domain_and_subtype_description="CODE"
                )
            except arcpy.ExecuteError as e:
                print(f"Error processing {file_name}: {e}")

if __name__ == '__main__':
    # Define paths
    gdb_path = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb"
    tiff_file_resample = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\Tiff File 2023_07 Resample"
    fishnet_label_clip = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\BEIJING CITY NEW.gdb\fishnet_label_Clip"
    output_excel_folder = r"D:\ArcGIS Pro\PROJECT\BEIJING CITY NEW\Excel 2023_07"

    # Set the environment
    with arcpy.EnvManager(scratchWorkspace=gdb_path, workspace=gdb_path):
        Model3(gdb_path, tiff_file_resample, fishnet_label_clip, output_excel_folder)