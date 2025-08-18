import os, processing
from qgis.core import QgsProcessingFeedback

input_dir  = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\03_Extracted"
output_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\04_Analysed"

sub_types = ["fuel"]  # terms to filter files

fb = QgsProcessingFeedback()
print(f"Scanning: {input_dir}")
all_gpkgs = [f for f in os.listdir(input_dir) if f.lower().endswith(".gpkg")]
print(f"Found {len(all_gpkgs)} .gpkg files (showing up to 10): {all_gpkgs[:10]}")

print(f"Filter terms: {sub_types}")
matched = [f for f in all_gpkgs if any(t.lower() in f.lower() for t in sub_types)]
print(f"Matched {len(matched)} files with filter (case-insensitive).")
import os, processing
from qgis.core import QgsProcessingFeedback

fb = QgsProcessingFeedback()

# 1) Build the file list that matched your filter (case-insensitive)
all_gpkgs = [f for f in os.listdir(input_dir) if f.lower().endswith(".gpkg")]
files = [f for f in all_gpkgs if any(t.lower() in f.lower() for t in sub_types)] if sub_types else all_gpkgs
print(f"[DEBUG] Will consider {len(files)} files: {files}")

# 2) Pair by base name (before _pt_fuel / _py_fuel)
pairs = {}
for fn in files:
    name, _ = os.path.splitext(fn)
    if name.endswith("-pt_fuel"):
        base = name[:-8]            # leaves trailing '-' if present; same for py, so they match
        pairs.setdefault(base, {})["pt"] = fn
    elif name.endswith("-py_fuel"):
        base = name[:-8]
        pairs.setdefault(base, {})["py"] = fn

if not pairs:
    raise RuntimeError("No pt/py pairs could be formed from the matched files — nothing to do.")

ran_any = False

for base, d in sorted(pairs.items()):
    if "pt" not in d or "py" not in d:
        print(f"[SKIP] {base!r}: need both point and polygon files. Have: {d}")
        continue

    pt_path = os.path.join(input_dir, d["pt"])
    py_path = os.path.join(input_dir, d["py"])

    print(f"\n[PROCESS] base={base!r}")
    print(f"  points:   {pt_path}")
    print(f"  polygons: {py_path}")

    # If each .gpkg has a single layer, passing the file path is fine.
    # If they have multiple layers, change to:  pt_path + f"|layername={YOUR_LAYER}", etc.
    params = {
        "INPUT": pt_path,          # points
        "PREDICATE": [2],          # disjoint
        "INTERSECT": py_path,      # polygons
        "OUTPUT": os.path.join(output_dir, f"{base}_pt_fuel_nopolymatch.gpkg")
        # or use "...|layername=desired_name" if you want a specific layer name
    }

    # Try native first, then qgis provider
    for alg in ("native:extractbylocation", "qgis:extractbylocation"):
        try:
            print(f"  Running {alg} …")
            processing.run(alg, params, feedback=fb)
            print(f"  Success: {alg}")
            ran_any = True
            break
        except Exception as e:
            print(f"  {alg} failed: {e}")

if not ran_any:
    raise RuntimeError("Matched files, but no algorithm run succeeded. See errors above.")

