# In qgis, set up so python can run in the python console. add the pbf files here: E:\Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload and then export the points (save with the name appended with 'pt') and multipolygons (save with the name appended with 'py')

import os
from qgis.core import (
    QgsVectorLayer,
    QgsProject,
    QgsVectorFileWriter,
    QgsProcessingFeatureSourceDefinition
)
import processing

# Set the input and output directories
input_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\01_Source"
output_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\02_Converted"

# Ensure the download directory exists
os.makedirs(output_dir, exist_ok=True)

# Loop through all .pbf files in the input directory
for filename in os.listdir(input_dir):
    if filename.endswith("wales-latest.osm.pbf"):
        filepath = os.path.join(input_dir, filename)
        name_base = os.path.splitext(os.path.splitext(filename)[0])[0]  # Removes ".osm.pbf"

        # Load the .pbf file (PBF supports virtual sublayers)
        uri = f"{filepath}|layername=points"
        points_layer = QgsVectorLayer(uri, f"{name_base}_points", "ogr")
        if points_layer.isValid():
            output_path = os.path.join(output_dir, f"{name_base}_pt.gpkg")
            QgsVectorFileWriter.writeAsVectorFormat(points_layer, output_path, "UTF-8", driverName="GPKG")
            print(f"Exported points to: {output_path[:-5]}")
        else:
            print(f"Points layer not found in: {filename[:-5]}")

        uri = f"{filepath}|layername=multipolygons"
        multipoly_layer = QgsVectorLayer(uri, f"{name_base}_multipolygons", "ogr")
        if multipoly_layer.isValid():
            output_path = os.path.join(output_dir, f"{name_base}_py.gpkg")
            QgsVectorFileWriter.writeAsVectorFormat(multipoly_layer, output_path, "UTF-8", driverName="GPKG")
            print(f"Exported multipolygons to: {output_path[:-5]}")
        else:
            print(f"Multipolygons layer not found in: {filename[:-5]}")

print("Finished extracting points & polygons from downloaded pbf'")