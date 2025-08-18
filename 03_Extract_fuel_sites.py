# In qgis, in each gpkg named *_py.gpkg' here \Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload select where 'amenity = fuel' and save with the same original name with a suffix of '_fuel'

import os
from qgis.core import (
    QgsVectorLayer,
    QgsVectorFileWriter
)

# Folder containing your .gpkg files
input_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\02_Converted"
output_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted"

# Apply attribute filter
expression = (
    "\"amenity\" = 'fuel' "
    "OR \"man_made\" = 'storage_tank' "
    "OR \"name\" = 'Fuel Depot' "
    "OR \"other_tags\" LIKE \'%fuel%\'"
)

geo_types = ["pt", "py"]
geo_types = ["_"]

for term in geo_types:
    for filename in sorted(os.listdir(input_dir)):
        if term in filename:
            full_path = os.path.join(input_dir, filename)
            old_base_name = os.path.splitext(filename)[0]  # Removes .gpkg
            base_name = old_base_name.replace("latest_", "", 1)
            fuel_output = os.path.join(output_dir, f"{base_name}_fuel.gpkg")

            # Load the layer
            layer = QgsVectorLayer(full_path, base_name, "ogr")
            
            if not layer.isValid():
                print(f"Invalid layer: {filename}")
                continue

            layer.setSubsetString(expression)

            # Check if any features match
            count = layer.featureCount()
            if layer.featureCount() == 0:
                print(f"  No fuel stations found in {filename}")
                continue

            # Export selected features
            error = QgsVectorFileWriter.writeAsVectorFormat(
                layer,
                fuel_output,
                "UTF-8",
                driverName="GPKG"
            )

            layer = QgsVectorLayer(fuel_output, base_name, "ogr")
            count = layer.featureCount()
            if layer.featureCount() == 0:
                print(f"  No fuel stations found in {filename[:-5]}")
            else:
                print(f"  {count} fuel stations found in {filename[:-5]}")

print("Finished 'Save polygon fuel sites from gpkg'")