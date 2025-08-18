# In qgis, in each gpkg named *_py.gpkg' here \Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload select where 'amenity = fuel' and save with the same original name with a suffix of '_fuel'

import os, processing
from qgis.core import (
    QgsVectorLayer,
    QgsProject,
    QgsProcessingFeedback,
    QgsVectorFileWriter
)

# Folder containing your .gpkg files
input_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted"
output_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\04_Analysed"

geo_types = "pt"
sub_types = ["east-sussex"]
prev_base = None
intersect_file = None
for term in sub_types:
    for filename in sorted(os.listdir(input_dir)):
        if term in filename:
            full_path = os.path.join(input_dir, filename)
            base_name = os.path.splitext(filename)[0]  # Removes .gpkg
            print(f"base_name: {base_name}")
            fuel_output = os.path.join(output_dir, f"{base_name}_nopolymatch.gpkg")
            print(f"fuel_output: {fuel_output}")
            layer = QgsVectorLayer(full_path, base_name, "ogr")
            out_path = output_dir
            result_uri = f"ogr:dbname='{fuel_output}' table='{base_name}_nopolymatch"

            # Check if any features match
            base = filename[:-13]  # strip last 13 chars (_pt_fuel.gpkg / _py_fuel.gpkg)
            print(f"prev_base: {prev_base}")
            print(f"base: {base}")
            print(f"filename[:-5]: {filename[:-5]}")
            if geo_types in filename:
                input = filename

                # if prev_base is not None and base == prev_base:
                #     # We already saw points for this base, so print both together
                #     print(f"points: {filename}, polygons: {prev_base}")
                #     # Run Extract by Location
                #     # QGIS 3.4 predicate order (qgis:extractbylocation): 0 intersect, 1 contain,
                #     # 2 disjoint, 3 equal, 4 touch, 5 overlap, 6 are within, 7 cross.
            else:
                print(f"input: {input}")
                params = {
                "INPUT": input,
                "PREDICATE": [2],            # <-- DISJOINT on QGIS 3.4
                "INTERSECT": filename,
                "OUTPUT": result_uri
                }
                fb = QgsProcessingFeedback()

                alg_ids = ["native:extractbylocation", "qgis:extractbylocation"]
                ok = False
                for alg in alg_ids:
                    try:
                        print(f"Running {alg} with PREDICATE=[2] (disjoint)…")
                        processing.run(alg, params, feedback=fb)
                        ok = True
                        print(f"Success with {alg}.")
                        break
                    except Exception as e:
                        print(f"{alg} failed: {e}")
                prev_base = base
                print(f"prev_base: {prev_base}")
                # intersect_file = 
            print("")

                    # # Load the layer
                    # layer = QgsVectorLayer(full_path, base_name, "ogr")
                    
                    # if not layer.isValid():
                    #     print(f"Invalid layer: {filename}")
                    #     continue

                    # layer.setSubsetString(expression)

                    # # Check if any features match
                    # count = layer.featureCount()
                    # if layer.featureCount() == 0:
                    #     print(f"  No fuel stations found in {filename}")
                    #     continue

                    # # Export selected features
                    # error = QgsVectorFileWriter.writeAsVectorFormat(
                    #     layer,
                    #     fuel_output,
                    #     "UTF-8",
                    #     driverName="GPKG"
                    # )

                    # layer = QgsVectorLayer(fuel_output, base_name, "ogr")
                    # count = layer.featureCount()
                    # if layer.featureCount() == 0:
                    #     print(f"  No fuel stations found in {filename[:-5]}")
                    # else:
                    #     print(f"  {count} fuel stations found in {filename[:-5]}")

print("Finished 'Save polygon fuel sites from gpkg'")