import arcpy

# Define file paths
polygon_shapefile = r"E:\Complete_Archive\01_Employment\02_Employers\03_Martello\02_Cleaned_Data\wales_subset_polygons.shp"
point_shapefile = r"E:\Complete_Archive\01_Employment\02_Employers\03_Martello\02_Cleaned_Data\ContLandSSites.shp"
output_shapefile = r"E:\Complete_Archive\01_Employment\02_Employers\03_Martello\02_Cleaned_Data\within500m_of_ContLandSSite.shp"

# Step 1: Create 500-meter buffer around the point shapefile (ContLandSSites.shp)
print("Creating 500 meter buffer around the point shapefile...")
buffer_shapefile = r"E:\Complete_Archive\01_Employment\02_Employers\03_Martello\02_Cleaned_Data\ContLandSSites_500m_buffer.shp"
arcpy.analysis.Buffer(point_shapefile, buffer_shapefile, "500 METERS")

# Step 2: Select polygons from wales_subset_polygons.shp that intersect with the buffer
print("Selecting polygons that intersect the 500 meter buffer...")
arcpy.management.MakeFeatureLayer(polygon_shapefile, "polygon_layer")
arcpy.management.SelectLayerByLocation("polygon_layer", "INTERSECT", buffer_shapefile)

# Step 3: Export selected polygons to a new shapefile (within500m_of_ContLandSSite.shp)
print("Exporting the selected polygons...")
arcpy.management.CopyFeatures("polygon_layer", output_shapefile)

# Step 4: Add a field to calculate the area in square kilometers
print("Adding 'Area_sq_km' field to the output shapefile...")
arcpy.management.AddField(output_shapefile, "Area_sqkm", "INTEGER")

# Step 7: Remove layers from the Table of Contents
print("Removing 'wales_subset_polygons.shp' and 'polygon_layer' from the Table of Contents...")
aprx = arcpy.mp.ArcGISProject("CURRENT")
map_obj = aprx.listMaps()[0]  # Assuming you have only one map in the project
layers = map_obj.listLayers()

# Loop through the layers and remove them if they match the file names
for layer in layers:
    if layer.name == polygon_shapefile.split("\\")[-1] or layer.name == "polygon_layer":
        map_obj.removeLayer(layer)

# Step 8: Confirmation
print(f"Final output shapefile saved to: {output_shapefile}")

