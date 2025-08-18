# --- CONFIG ---
py_path  = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\02_Converted\bedfordshire-latest_py.gpkg"
pt_path  = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\bedfordshire-latest_pt_fuel.gpkg"
out_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\bedfordshire-latest_py_fuel_from_pts.gpkg"

# If your GPKGs have multiple internal layers, set names; else leave as None
py_layername = None  # e.g. "polygons"
pt_layername = None  # e.g. "points"

# Spatial relation: "contains" (inside only) or "intersects" (inside or on boundary)
relation = "contains"

# Fields to delete in the final output
fields_to_drop = [
    "aeroway","admin_level","barrier","boundary","craft",
    "osm_way_id","geological","historic","leisure","natural",
    "office","place","shop","sport","tourism"
]

# --- SCRIPT ---
from pathlib import Path
from datetime import datetime
import os, time

from qgis.core import QgsVectorLayer, QgsProject, QgsVectorFileWriter
import processing

def log(msg): print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
def uri(path, layername=None): return f"{Path(path).as_posix()}|layername={layername}" if layername else path
def to_layer(obj, name_hint="layer"):
    return obj if isinstance(obj, QgsVectorLayer) else QgsVectorLayer(obj, name_hint, "ogr")

# Load inputs (do NOT add to project)
py_layer = QgsVectorLayer(uri(py_path, py_layername), "bedfordshire-latest_py", "ogr")
pt_layer = QgsVectorLayer(uri(pt_path, pt_layername), "bedfordshire-latest_pt_fuel", "ogr")
if not py_layer.isValid() or not pt_layer.isValid():
    raise RuntimeError("Could not load one or both input layers. Check paths and layer names.")

# Predicate mapping
pred = {"intersects":[0], "contains":[1]}.get(relation.lower(), [1])

# Clean old output for a fresh write
outp = Path(out_path)
if outp.exists():
    try:
        os.remove(outp)
        log(f"Removed existing file: {outp}")
    except Exception as e:
        log(f"Warning: couldn't remove existing file ({e}); will try to overwrite.")

# 1) Extract polygons by location -> memory
log(f"Extracting polygons that {relation} points…")
t0 = time.perf_counter()
res_loc = processing.run("native:extractbylocation", {
    "INPUT": py_layer,
    "PREDICATE": pred,
    "INTERSECT": pt_layer,
    "OUTPUT": "memory:"
})
loc_layer = to_layer(res_loc["OUTPUT"], "loc")
log(f"Location extract done in {time.perf_counter()-t0:.2f}s")

# 2) Remove features with type='boundary' -> memory
expr = "coalesce(\"type\", '') <> 'boundary'"
log("Filtering out features where type = 'boundary'…")
t1 = time.perf_counter()
res_keep = processing.run("native:extractbyexpression", {
    "INPUT": loc_layer,
    "EXPRESSION": expr,
    "OUTPUT": "memory:"
})
keep_layer = to_layer(res_keep["OUTPUT"], "keep")
log(f"Filter done in {time.perf_counter()-t1:.2f}s")

# 3) Delete unwanted fields and save to GeoPackage
existing = {f.name() for f in keep_layer.fields()}
to_drop = [f for f in fields_to_drop if f in existing]

log(f"Deleting fields: {to_drop if to_drop else 'none present'} …")
t2 = time.perf_counter()
ok = False
if to_drop:
    # Try native deletecolumn; fall back if needed
    try:
        res_drop = processing.run("native:deletecolumn", {
            "INPUT": keep_layer,
            "COLUMN": to_drop,
            "OUTPUT": str(outp)
        })
        out_final = res_drop["OUTPUT"]
        ok = True
    except Exception:
        res_drop = processing.run("qgis:deletecolumn", {
            "INPUT": keep_layer,
            "COLUMN": to_drop,
            "OUTPUT": str(outp)
        })
        out_final = res_drop["OUTPUT"]
        ok = True
else:
    # No fields to drop -> just save features
    try:
        res_save = processing.run("native:savefeatures", {
            "INPUT": keep_layer,
            "OUTPUT": str(outp)
        })
        out_final = res_save["OUTPUT"]
        ok = True
    except Exception:
        # Fallback writer (older builds)
        try:
            opts = QgsVectorFileWriter.SaveVectorOptions()
            opts.driverName = "GPKG"
            opts.fileEncoding = "UTF-8"
            opts.layerName = outp.stem
            err, new_path, new_name = QgsVectorFileWriter.writeAsVectorFormatV2(
                keep_layer, str(outp), QgsProject.instance().transformContext(), opts
            )
            ok = (err == QgsVectorFileWriter.NoError)
            out_final = str(outp)
        except Exception:
            ok = False

log(f"Write step done in {time.perf_counter()-t2:.2f}s")
if not ok:
    raise RuntimeError("Failed to write final output.")

# 4) ONLY load the output layer into QGIS
out_layer = QgsVectorLayer(str(outp), outp.stem, "ogr")
if out_layer.isValid():
    QgsProject.instance().addMapLayer(out_layer)
    log(f"Loaded output layer: {outp.stem}")
else:
    log("Warning: output layer could not be loaded.")
