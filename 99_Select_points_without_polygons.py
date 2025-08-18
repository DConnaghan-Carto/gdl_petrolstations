# disjoint_extract_qgis34.py
# QGIS 3.4-compatible: disjoint == PREDICATE [2]

import os, time, processing
from qgis.core import (
    QgsVectorLayer, QgsProject, QgsProcessingFeedback,
    QgsMessageLog, Qgis
)

# --- INPUTS (not added to map) ---
pt_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\buckinghamshire-latest_pt_fuel.gpkg"
py_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\buckinghamshire-latest_py_fuel.gpkg"
# If a GPKG has multiple layers, append |layername=YourLayerName to each path.

# --- OUTPUT ---
out_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\04_Analysed\buckinghamshire-nopolygon_pt_fuel.gpkg"
out_layer_name = "buckinghamshire_nopolygon_pt_fuel"   # no .gpkg in the layer name
# Robust OGR sink URI:
result_uri = f"ogr:dbname='{out_path}' table='{out_layer_name}'"
# For loading after:
load_uri = f"{out_path}|layername={out_layer_name}"

log_path = out_path + ".log"
fb = QgsProcessingFeedback()

def log(msg):
    msg = str(msg)
    try:
        fb.pushInfo(msg)
        QgsMessageLog.logMessage(msg, "DisjointExport", Qgis.Info)
    finally:
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
        except Exception:
            pass

# fresh log
try:
    if os.path.exists(log_path):
        os.remove(log_path)
except Exception:
    pass

log("=== Disjoint export (QGIS 3.4): start ===")

# Ensure output dir exists
out_dir = os.path.dirname(out_path)
if not os.path.isdir(out_dir):
    raise Exception(f"Output folder does not exist:\n{out_dir}")

# Sanity-check inputs load
for pth, name in [(pt_path, "points"), (py_path, "polygons")]:
    lyr = QgsVectorLayer(pth, f"__check_{name}", "ogr")
    if not lyr.isValid():
        raise Exception(f"{name.capitalize()} layer failed to load. If the GPKG has multiple layers, "
                        f"append |layername=... to the path:\n{pth}")

# Remove existing output file so we can write a clean one
if os.path.exists(out_path):
    try:
        os.remove(out_path)
        log(f"Removed existing output: {out_path}")
    except Exception as e:
        raise Exception(f"Could not remove existing output. Close it in QGIS/Explorer and retry.\nDetails: {e}")

# Run Extract by Location
# QGIS 3.4 predicate order (qgis:extractbylocation): 0 intersect, 1 contain, 2 disjoint, 3 equal,
# 4 touch, 5 overlap, 6 are within, 7 cross.
params = {
    "INPUT": pt_path,
    "PREDICATE": [2],            # <-- DISJOINT on QGIS 3.4
    "INTERSECT": py_path,
    "OUTPUT": result_uri
}

alg_ids = ["native:extractbylocation", "qgis:extractbylocation"]
ok = False
for alg in alg_ids:
    try:
        log(f"Running {alg} with PREDICATE=[2] (disjoint)…")
        processing.run(alg, params, feedback=fb)
        ok = True
        log(f"Success with {alg}.")
        break
    except Exception as e:
        log(f"{alg} failed: {e}")

if not ok:
    raise Exception("Extract by Location failed with both 'native:' and 'qgis:' providers.")

# Load only the exported layer
out_layer = QgsVectorLayer(load_uri, out_layer_name, "ogr")
if not out_layer.isValid():
    raise Exception("Output was written but could not be opened as a layer.")

QgsProject.instance().addMapLayer(out_layer)
cnt = out_layer.featureCount()
log(f"Added exported layer. Feature count: {cnt}")
log(f"=== Completed. Output: {out_path} ===")
