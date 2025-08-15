# In qgis, in each gpkg named *_py.gpkg' here \Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload select where 'amenity = fuel' and save with the same original name with a suffix of '_fuel'
from pathlib import Path

import os
from qgis.core import (
    QgsVectorLayer,
    QgsVectorFileWriter
)

# Folder containing your .gpkg files
input_dir = Path(r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted")

files = sorted(input_dir.iterdir())  # sorted for predictable order
prev_base = None

for filename in files:
    full_path = os.path.join(input_dir, filename)
    base_name = os.path.splitext(filename)[0]  # Removes .gpkg
    print(filename[:-11])
    # Load the layer
    layer = QgsVectorLayer(full_path, base_name, "ogr")
    
    if not layer.isValid():
        print(f"Invalid layer: {filename}")
        continue

    # Check if any features match
    count = layer.featureCount()
    print
    # if layer.featureCount() == 0:
    #     print(f"  No fuel stations found in {filename[:-5]}")
    # else:
    #     print(f"  {count} fuel stations found in {filename[:-5]}")

    base = filename.name[:-12]  # strip last 12 chars (_pt.gpkg / _py.gpkg)
    if prev_base is not None and base == prev_base:
        print(f"Same base as previous: {filename.name}  (base='{base}')")
    else:
        print("New file")
    prev_base = base

print("Finished 'Compared features counts between points and polygons'")