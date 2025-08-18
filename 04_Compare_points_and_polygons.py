# In qgis, in each gpkg named *_py.gpkg' here \Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload select where 'amenity = fuel' and save with the same original name with a suffix of '_fuel'
from pathlib import Path

import os
from qgis.core import (
    QgsVectorLayer,
    QgsVectorFileWriter
)

# Folder containing your .gpkg files
input_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted"

# files = sorted(input_dir.iterdir())  # sorted for predictable order
prev_base = None
geo_types = ["latest"]

for term in geo_types:
    for filename in sorted(os.listdir(input_dir)):
        if term in filename:
            full_path = os.path.join(input_dir, filename)
            base_name = os.path.splitext(filename)[0]  # Removes .gpkg
            # Load the layer
            layer = QgsVectorLayer(full_path, base_name, "ogr")
            
            if not layer.isValid():
                print(f"Invalid layer: {filename}")
                continue

            # Check if any features match
            base = filename[:-13]  # strip last 12 chars (_pt.gpkg / _py.gpkg)

            count = layer.featureCount()

            if prev_base is not None and base == prev_base:
                diff = prev_count - count
                # We already saw points for this base, so print both together
                print(f"points: {prev_count:>4}, polygons: {count:>4}, difference: {diff:>5} in {filename[:-20]}")
            else:
                # This is the points file; store count for later
                prev_count = count
            prev_base = base

print("Finished 'Compared features counts between points and polygons'")