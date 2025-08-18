# --- CONFIG: set your paths and (optionally) layer names ---
py_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\02_Converted\bedfordshire-latest_py.gpkg"
pt_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\bedfordshire-latest_pt_fuel.gpkg"

# Output GeoPackage (will be overwritten if exists)
out_path = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted\bedfordshire-latest_py_fuel_from_pts.gpkg"

# If your GPKGs contain multiple layers and you know the names, set these; otherwise leave as None
py_layername = None  # e.g. "polygons"
pt_layername = None  # e.g. "points"

# --- SCRIPT (no edits needed below) ---
from pathlib import Path
from datetime import datetime
import time
import os

from qgis.core import (
    QgsVectorLayer, QgsProject, QgsFeatureRequest, QgsSpatialIndex,
    QgsCoordinateTransform, QgsDistanceArea, QgsWkbTypes, QgsVectorFileWriter
)

# ---------- tiny timestamped logger ----------
t0_all = time.perf_counter()
def _ts():
    return datetime.now().strftime("%H:%M:%S")
def log(msg):
    print(f"[{_ts()}] {msg}")

log("Starting 'Select smallest polygons containing points' job...")

def list_gpkg_layers(gpkg_path):
    """Return layer names in the GeoPackage using GDAL/OGR (works on older QGIS)."""
    try:
        from osgeo import ogr
    except Exception:
        return []
    ds = ogr.Open(gpkg_path)
    if ds is None:
        return []
    names = []
    for i in range(ds.GetLayerCount()):
        lyr = ds.GetLayerByIndex(i)
        if lyr is not None:
            names.append(lyr.GetName())
    return names

def load_vector(gpkg_path, layername, label, want_geom):
    """
    Load a vector layer from a GPKG.
    - If layername is provided, use it.
    - Else try simple open; if invalid, enumerate layers via GDAL/OGR and pick
      the first whose geometry type matches want_geom ('point' or 'polygon').
    """
    gpkg_path_posix = Path(gpkg_path).as_posix()

    def matches_geom(lyr):
        if want_geom is None:
            return True
        g = lyr.geometryType()
        if want_geom == 'point':
            return g == QgsWkbTypes.PointGeometry
        if want_geom == 'polygon':
            return g == QgsWkbTypes.PolygonGeometry
        return True

    # Option 1: explicit layer name
    if layername:
        uri = f"{gpkg_path_posix}|layername={layername}"
        lyr = QgsVectorLayer(uri, label, "ogr")
        if lyr.isValid():
            return lyr
        raise RuntimeError(f"Failed to load '{label}' from {gpkg_path} with layername='{layername}'")

    # Option 2: simple open (works if GPKG has a single vector layer)
    lyr = QgsVectorLayer(gpkg_path, label, "ogr")
    if lyr.isValid() and matches_geom(lyr):
        return lyr

    # Option 3: enumerate via GDAL/OGR and pick a matching geometry
    cand_names = list_gpkg_layers(gpkg_path)
    for nm in cand_names:
        uri = f"{gpkg_path_posix}|layername={nm}"
        l = QgsVectorLayer(uri, label, "ogr")
        if l.isValid() and matches_geom(l):
            return l

    # Last resort: any valid sublayer
    for nm in cand_names:
        uri = f"{gpkg_path_posix}|layername={nm}"
        l = QgsVectorLayer(uri, label, "ogr")
        if l.isValid():
            return l

    raise RuntimeError(f"Failed to load any suitable layer from {gpkg_path}")

# Load layers
t_load = time.perf_counter()
log(f"Loading polygon layer: {py_path}")
py = load_vector(py_path, py_layername, "bedfordshire_py", want_geom="polygon")
log(f"Loading point layer:   {pt_path}")
pt = load_vector(pt_path, pt_layername, "bedfordshire_pt", want_geom="point")
log(f"Layers loaded in {time.perf_counter() - t_load:.2f}s")

# CRS transform (point -> polygon CRS if needed)
transform = None
if pt.crs() != py.crs():
    transform = QgsCoordinateTransform(pt.crs(), py.crs(), QgsProject.instance())
    log(f"CRS differs, will transform points from {pt.crs().authid()} to {py.crs().authid()}")

# Spatial index on polygons for speed
t_idx = time.perf_counter()
log("Building spatial index on polygons...")
poly_index = QgsSpatialIndex(py.getFeatures())
log(f"Spatial index built in {time.perf_counter() - t_idx:.2f}s")

# Area measurement: planar if projected; otherwise geodesic
if not py.crs().isGeographic():
    def poly_area(g):
        return g.area()
else:
    da = QgsDistanceArea()
    da.setSourceCrs(py.crs(), QgsProject.instance().transformContext())
    try:
        da.setEllipsoid(QgsProject.instance().ellipsoid())
    except Exception:
        pass
    def poly_area(g):
        return da.measureArea(g)

# Process points
total_points = pt.featureCount()
log(f"Processing {total_points} points...")
t_pts = time.perf_counter()

selected_poly_ids = set()
missed_points = 0
processed_points = 0

# Progress cadence: ~20 updates across the run (min 1)
progress_every = max(1, total_points // 20) if total_points else 1

for p in pt.getFeatures():
    g_pt = p.geometry()
    if not g_pt or g_pt.isEmpty():
        processed_points += 1
        continue

    if transform:
        g_pt.transform(transform)  # in-place

    # candidate polygons from bbox
    cand_ids = poly_index.intersects(g_pt.boundingBox())
    if not cand_ids:
        missed_points += 1
        processed_points += 1
        if processed_points % progress_every == 0 or processed_points == total_points:
            elapsed = time.perf_counter() - t_pts
            rate = processed_points / elapsed if elapsed > 0 else 0.0
            remaining = total_points - processed_points
            eta = remaining / rate if rate > 0 else 0.0
            log(f"Progress {processed_points}/{total_points} "
                f"({processed_points/total_points:.1%}) | elapsed {elapsed:.1f}s | ETA {eta:.1f}s")
        continue

    min_area = None
    min_poly_id = None

    for poly in py.getFeatures(QgsFeatureRequest().setFilterFids(cand_ids)):
        g_poly = poly.geometry()
        if not g_poly or g_poly.isEmpty():
            continue

        # For points, 'intersects' == inside OR on boundary (stand-in for 'covers')
        if not g_poly.intersects(g_pt):
            continue

        a = poly_area(g_poly)
        if (min_area is None) or (a < min_area):
            min_area = a
            min_poly_id = poly.id()

    if min_poly_id is not None:
        selected_poly_ids.add(min_poly_id)
    else:
        missed_points += 1

    processed_points += 1
    if processed_points % progress_every == 0 or processed_points == total_points:
        elapsed = time.perf_counter() - t_pts
        rate = processed_points / elapsed if elapsed > 0 else 0.0
        remaining = total_points - processed_points
        eta = remaining / rate if rate > 0 else 0.0
        log(f"Progress {processed_points}/{total_points} "
            f"({processed_points/total_points:.1%}) | elapsed {elapsed:.1f}s | ETA {eta:.1f}s")

# Apply selection on the polygon layer
t_sel = time.perf_counter()
py.removeSelection()
py.selectByIds(list(selected_poly_ids))
log(f"Applied selection on polygons in {time.perf_counter() - t_sel:.2f}s")
log(f"Selected polygons: {len(selected_poly_ids)}; points with no polygon: {missed_points}")

# -------- EXPORT: save selected polygons to new GPKG and load it --------
out_path = Path(out_path)
out_layer_name = out_path.stem  # layer name inside GPKG

# Try to overwrite cleanly if the file already exists (helps older APIs)
if out_path.exists():
    try:
        os.remove(out_path)
        log(f"Removed existing file: {out_path}")
    except Exception as e:
        log(f"Warning: could not remove existing file ({e}); attempting overwrite.")

log(f"Saving selected polygons to: {out_path}")

saved_ok = False
try:
    # Preferred (newer) API
    opts = QgsVectorFileWriter.SaveVectorOptions()
    opts.driverName = "GPKG"
    opts.fileEncoding = "UTF-8"
    opts.onlySelected = True
    opts.layerName = out_layer_name
    try:
        # Overwrite if supported
        opts.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile
    except AttributeError:
        pass

    err, new_path, new_name = QgsVectorFileWriter.writeAsVectorFormatV2(
        py, str(out_path), QgsProject.instance().transformContext(), opts
    )
    if err == QgsVectorFileWriter.NoError:
        saved_ok = True
        log(f"Saved (V2) → {new_path} | layer '{new_name}'")
    else:
        log(f"Save error (V2): code {err}")
except Exception as e:
    log(f"V2 save not available or failed: {e}")

if not saved_ok:
    # Fallback (older) API
    err = QgsVectorFileWriter.writeAsVectorFormat(
        py, str(out_path), "UTF-8", py.crs(), "GPKG",
        onlySelected=True, layerName=out_layer_name
    )
    if err != QgsVectorFileWriter.NoError:
        raise RuntimeError(f"Export failed with error code {err}")
    log("Saved (legacy API).")

# Load the new layer into the project
uri = f"{out_path.as_posix()}|layername={out_layer_name}"
exported = QgsVectorLayer(uri, out_layer_name, "ogr")
if exported.isValid():
    QgsProject.instance().addMapLayer(exported)
    log(f"Loaded exported layer into QGIS: {out_layer_name}")
else:
    # Try simple open as a fallback
    exported2 = QgsVectorLayer(str(out_path), out_layer_name, "ogr")
    if exported2.isValid():
        QgsProject.instance().addMapLayer(exported2)
        log(f"Loaded exported file (single-layer open): {out_layer_name}")
    else:
        log("Warning: Exported layer could not be loaded into the project.")

# Final summary
elapsed_all = time.perf_counter() - t0_all
log(f"Processed points: {processed_points}")
log(f"Done in {elapsed_all:.2f}s")
