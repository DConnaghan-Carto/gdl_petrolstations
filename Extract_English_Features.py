def extract_fuel_from_points(root):
    ''' extract from the osm point data all features within 500m of the fuel point features '''
import os
sep = os.path.sep
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
arcpy.env.overwriteOutput = True
arcpy.env.workspace = root + "03_Results/fuel"
# Define file paths
output_folder = root + "03_Results/"

# Step 1: Create 50-meter buffer around the point shapefile (FuelSite_Points.shp)
buffer_shapefile = root + "02_Cleaned_Data/FuelSites_500m_buffer.shp"

# List all shapefiles in the workspace
for shapefiles in arcpy.ListFeatureClasses():
    print("1: " + shapefiles)
# Loop through each shapefile in the directory
    if shapefiles.endswith("polygons.shp"):
        # Get the full path of the shapefile
        shapefile_path = os.path.join(arcpy.env.workspace, shapefiles)
        
        # Check if the shapefile is a polygon feature
        desc = arcpy.Describe(shapefile_path)
        if desc.shapeType == 'Polygon':
            try:
                # Get the first part of the shapefile name (before the first '_')
                shapefile_name = shapefiles.split('_')[0]
                
                polygon_shapefile = root + "01_Original_Data/OSM/" + shapefiles

                # Define the output shapefile path
                output_shapefile = os.path.join(output_folder, f"{shapefile_name}_within50m_of_FuelPoints.shp")

                arcpy.management.MakeFeatureLayer(polygon_shapefile, "polygon_layer")
                arcpy.management.SelectLayerByLocation("polygon_layer", "INTERSECT", buffer_shapefile)

                # Step 3: Export selected polygons to a new shapefile ('county'_within500m_of_ContLandSSite.shp)
                arcpy.management.CopyFeatures("polygon_layer", output_shapefile)
                
                # Select polygons that intersect with the buffer shapefile
                arcpy.SelectLayerByLocation_management("polygon_layer", "INTERSECT", buffer_shapefile)
                
                print(f"Successfully selected polygons from {shapefiles} and saved to {output_shapefile}")
            except Exception as e:
                print(f"Error processing {shapefiles}: {e}")
print("completed 'extract_fuel_from_points'")

-----------------------------------------------------------------------------------------------------------------------------------------
def list_initial_and_results(root):

import arcpy
import os
sep = os.path.sep
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
arcpy.env.overwriteOutput = True
arcpy.env.workspace = root + "03_Results/Fuel"

print("-----------------------------------------------------------------------------------------------------------------------------------------")

pbf_folder_path = root + "01_Original_Data/OSM/geofabrik"
# List all shapefiles in the folder
pbf_files = [f for f in os.listdir(pbf_folder_path) if f.endswith(".pbf")]
pbf_list = []
# Loop through each shapefile and append to the new shapefile
for pbf_file in sorted(pbf_files):
    # add to pbflist
    county_name = pbf_file.split('-latest')[0]
    pbf_list.append(county_name)
print("Elements in pbf_list:")
print(pbf_list)
print("")

####---
# List all shapefiles in the folder
import os
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
datasets = [
            ["cland", "03_Results/ContaminatedLand/ContLand_within500m", "within"],
            ["osmpoint", "01_Original_Data/OSM/shapefile", "_"],
            ["osmploy", "01_Original_Data/OSM/shapefile", "_"],
            ["fuelpoint", "03_Results/Fuel/FuelOnSite", "_Fuel"],
            ["fuelpoly", "03_Results/Fuel/FuelOnSite", "_Fuel"]
            ]
            
# loop through the table
for dataset in datasets:
    print(dataset[0], root + dataset[1])
    feat = dataset[0]
    name = dataset[1]
    char = dataset[2]
    # List all shapefiles in the folder
    gen_files = feat + "_files"
    gen_files = [f for f in os.listdir(cland_folder_path) if f.endswith(".shp")]
    gen_lists = feat + "_list" = []
    # Loop through each shapefile and append to the new shapefile
    for gen_file in sorted(gen_files):
        # add to clandlist
        county_name = gen_file.split(dataset[2])[0]
        gen_lists.append(county_name)
print(gen_lists)
        
cland_folder_path = root + "03_Results/ContaminatedLand/ContLand_within500m"
cland_files = [f for f in os.listdir(cland_folder_path) if f.endswith(".shp")]
cland_list = []
# List all shapefiles in the folder
osmpoint_folder_path = root + "01_Original_Data/OSM/shapefile"
osmpoint_files = [f for f in os.listdir(osmpoint_folder_path) if f.endswith("points.shp")]
osmpoint_list = []
# List all shapefiles in the folder
osmpoly_folder_path = root + "01_Original_Data/OSM/shapefile"
osmpoly_files = [f for f in os.listdir(osmpoly_folder_path) if f.endswith("polygons.shp")]
osmpoly_list = []
# List all shapefiles in the folder
fuelpoint_folder_path = root + "03_Results/Fuel/FuelOnSite"
fuelpoint_files = [f for f in os.listdir(fuelpoint_folder_path) if f.endswith("point.shp")]
fuelpoint_list = []
# List all shapefiles in the folder
fuelpoly_folder_path = root + "03_Results/Fuel/FuelOnSite"
fuelpoly_files = [f for f in os.listdir(fuelpoly_folder_path) if f.endswith("poly.shp")]
fuelpoly_list = []

# List all shapefiles in the folder
cland_files = [f for f in os.listdir(cland_folder_path) if f.endswith(".shp")]
cland_list = []
# Loop through each shapefile and append to the new shapefile
for cland_file in sorted(cland_files):
    # add to clandlist
    county_name = cland_file.split('_within')[0]
    cland_list.append(county_name)

# compare pbf_list with clandfile
# Use list comprehension to find elements in clandfile niot in pbf_list
not_in_list1 = [item for item in pbf_list if item not in cland_list]

# Print the result
print("Elements in cland_list not in pbf_list:")
print(not_in_list1)
print("")

####---
osmpoint_folder_path = root + "01_Original_Data/OSM/shapefile"
# List all shapefiles in the folder
osmpoint_files = [f for f in os.listdir(osmpoint_folder_path) if f.endswith("points.shp")]
osmpoint_list = []
# Loop through each shapefile and append to the new shapefile
for osmpoint_file in sorted(osmpoint_files):
    # add to osm_pointlist
    county_name = osmpoint_file.split('_')[0]
    osmpoint_list.append(county_name)

# Use list comprehension to find elements in osmpoint_list not in pbf_list
not_in_list1 = [item for item in pbf_list if item not in osmpoint_list]

# Print the result
print("Elements in osmpoint_list not in pbf_list:")
print(not_in_list1)
print("")

####---
osmpoly_folder_path = root + "01_Original_Data/OSM/shapefile"
# List all shapefiles in the folder
osmpoly_files = [f for f in os.listdir(osmpoly_folder_path) if f.endswith("polygons.shp")]
osmpoly_list = []
# Loop through each shapefile and append to the new shapefile
for osmpoly_file in sorted(osmpoly_files):
    # add to osmpoly_list
    county_name = osmpoly_file.split('_')[0]
    osmpoly_list.append(county_name)

# Use list comprehension to find elements in osmpoly_list not in pbf_list
not_in_list1 = [item for item in pbf_list if item not in osmpoly_list]

# Print the result
print("Elements in osmpoly_list not in pbf_list:")
print(not_in_list1)
print("")

####---
fuelpoint_folder_path = root + "03_Results/Fuel/FuelOnSite"
# List all shapefiles in the folder
fuelpoint_files = [f for f in os.listdir(fuelpoint_folder_path) if f.endswith("point.shp")]
fuelpoint_list = []
# Loop through each shapefile and append to the new shapefile
for fuelpoint_file in sorted(fuelpoint_files):
    # add to fuel_polylist
    county_name = fuelpoint_file.split('_Fuel')[0]
    fuelpoint_list.append(county_name)

# Use list comprehension to find elements in osmpoly_list not in pbf_list
not_in_list1 = [item for item in pbf_list if item not in fuelpoint_list]

# Print the result
print("Elements in fuelpoint_list not in pbf_list:")
print(not_in_list1)
print("")

####---
fuelpoly_folder_path = root + "03_Results/Fuel/FuelOnSite"
# List all shapefiles in the folder
fuelpoly_files = [f for f in os.listdir(fuelpoly_folder_path) if f.endswith("poly.shp")]
fuelpoly_list = []
# Loop through each shapefile and append to the new shapefile
for fuelpoly_file in sorted(fuelpoly_files):
    # add to fuel_polylist
    county_name = fuelpoly_file.split('_Fuel')[0]
    fuelpoly_list.append(county_name)

# Use list comprehension to find elements in fuelpoly_list not in pbf_list
not_in_list1 = [item for item in pbf_list if item not in fuelpoly_list]

# Print the result
print("Elements in fuelpoly_list not in pbf_list:")
print(not_in_list1)
print("")

print("completed 'list_initial_and_results'")

-----------------------------------------------------------------------------------------------------------------------------------------

def combine_fuel_frompoint_poly(root):
    ''' stage 7: 
    combine all the fuel polygon features into one file england_wales '''

import arcpy
import os
sep = os.path.sep
arcpy.env.overwriteOutput = True
# Set the folder path
orig_folder  = root + "03_Results/fuel/fuel_onsite/"
folder_path = root + "03_Results/fuel/"
arcpy.env.workspace = orig_folder

# Define the path for the new empty shapefile (englandwales_within50m_fuelsites_py.shp)
new_shapefile = os.path.join(folder_path, "englandwales_within50m_fuelsites_py.shp")

# Define the reference shapefile to copy schema from (kent_within50m_fuelsites_py.shp)
reference_shapefile = os.path.join(orig_folder, "kent_within50m_fuelsites_py.shp")

# Set the spatial reference EPSG:27700 (British National Grid)
spatial_ref_27700 = arcpy.SpatialReference(27700)

# Create an empty shapefile based on the reference shapefile schema with EPSG:27700
arcpy.management.CreateFeatureclass(folder_path, "englandwales_within50m_fuelsites_py.shp",
                                    "POLYGON", reference_shapefile,
                                    spatial_reference = spatial_ref_27700)
print(f"Empty shapefile 'englandwales_within50m_fuelsites_py' created based on \n{reference_shapefile} with EPSG:27700")

# Loop through each shapefile and append to the new shapefile
for shapefiles in sorted(arcpy.ListFeatureClasses("*west-s*within50m_fuelsites_py*")):
    try:
        # Full path to the shapefile to append
        shapefile_path = os.path.join(orig_folder, shapefiles)
        
        # Append the features from each shapefile to the new shapefile
        arcpy.management.Append(shapefile_path, new_shapefile, "NO_TEST")
        print(f"Appended {shapefile_path}")
    except Exception as e:
        print(f"Error appending {shapefiles}: {e}")

# Add a new field 'Area_sq_km' to store the area values in square kilometers
arcpy.management.AddField(new_shapefile, "Area_sq_km", "DOUBLE")

# Calculate the area in square kilometers for each feature
arcpy.management.CalculateField(new_shapefile, "Area_sq_km", 
                                "!shape.area@SQUAREKILOMETERS!",
                                expression_type="PYTHON3")

print(f"\nArea in square km's calculated in 'Area_sq_km' for 'englandwales_within50m_fuelsites_py.shp'")

# Delete features where the 'Area_sq_km' value is greater than 5
with arcpy.da.UpdateCursor(new_shapefile, ["Area_sq_km", "FID"]) as cursor:
    for row in cursor:
        if row[0] > 5:  
            # Delete the feature by its FID
            cursor.deleteRow()
    
print("\ncompleted 'combine_fuel_frompoint_poly'")

-----------------------------------------------------------------------------------------------------------------------------------------

def combine_fuel_frompoly_poly(root):
    ''' stage 6: 
    combine all the fuel polygon features into one file england_wales '''

import arcpy
import os
sep = os.path.sep
arcpy.env.overwriteOutput = True
# Set the folder path
orig_folder  = root + "03_Results/fuel/fuel_onsite/"
folder_path = root + "03_Results/fuel/"
arcpy.env.workspace = orig_folder

# Define the path for the new empty shapefile (englandwales_fuelfrompoly_within500m.shp)
new_shapefile = os.path.join(folder_path, "englandwales_fuelfrompoly_within500m_py.shp")

# Define the reference shapefile to copy schema from (kent_fuelsites_frompoly_py.shp)
reference_shapefile = os.path.join(orig_folder, "kent_fuelsites_frompoly_py.shp")

# Set the spatial reference EPSG:27700 (British National Grid)
spatial_ref_27700 = arcpy.SpatialReference(27700)

# Create an empty shapefile based on the reference shapefile schema with EPSG:27700
arcpy.management.CreateFeatureclass(folder_path, "englandwales_fuelfrompoly_within500m_py.shp",
                                    "POLYGON", reference_shapefile,
                                    spatial_reference = spatial_ref_27700)
print(f"Empty shapefile 'englandwales_fuelfrompoly_within500m_py' created based on \n{reference_shapefile} with EPSG:27700")

# Loop through each shapefile and append to the new shapefile
for shapefiles in sorted(arcpy.ListFeatureClasses("*frompoly_py*")):
    try:
        # Full path to the shapefile to append
        shapefile_path = os.path.join(orig_folder, shapefiles)
        
        # Append the features from each shapefile to the new shapefile
        arcpy.management.Append(shapefile_path, new_shapefile, "NO_TEST")
        print(f"Appended {shapefile_path}")
    except Exception as e:
        print(f"Error appending {shapefiles}: {e}")

# Add a new field 'Area_sq_km' to store the area values in square kilometers
arcpy.management.AddField(new_shapefile, "Area_sq_km", "DOUBLE")

# Calculate the area in square kilometers for each feature
arcpy.management.CalculateField(new_shapefile, "Area_sq_km", 
                                "!shape.area@SQUAREKILOMETERS!",
                                expression_type="PYTHON3")

print(f"\nArea in square km's calculated in 'Area_sq_km' for 'englandwales_contland_within500m_py.shp'")

# Delete features where the 'Area_sq_km' value is greater than 5
with arcpy.da.UpdateCursor(new_shapefile, ["Area_sq_km", "FID"]) as cursor:
    for row in cursor:
        if row[0] > 5:  
            # Delete the feature by its FID
            cursor.deleteRow()
    
print("\ncompleted 'combine_fuel_frompoly_poly'")

-----------------------------------------------------------------------------------------------------------------------------------------

def find_within50m_fuelpoint(root):
    ''' stage 5: 
    extract from the osm data all features within 50m of the fuel point features '''

import arcpy
import os
sep = os.path.sep
arcpy.env.overwriteOutput = True
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
orig_folder = root + "01_Original_Data/OSM/shapefile/"
output_folder = root + "03_Results/fuel/fuel_onsite/"
arcpy.env.workspace = orig_folder
# Define file paths

# List all shapefiles in the workspace
for shapefiles in sorted(arcpy.ListFeatureClasses("*polygon*")):
    # Get the full path of the shapefile
    shapefile_path = os.path.join(arcpy.env.workspace, shapefiles)
    print("1: " + shapefile_path)
        
    try:
        # Get the first part of the shapefile name (before the first '_')
        shapefile_name = shapefiles.split('_')[0]
        print("2: " + shapefile_name)
                
        # Define the output shapefile path
        compare_shapefile = os.path.join(output_folder, f"{shapefile_name}_fuelsites_frompoly_py.shp")
        print("3: " + compare_shapefile)
        output_shapefile = os.path.join(output_folder, f"{shapefile_name}_within50m_fuelsites_py.shp")
        print("4: " + output_shapefile)

        arcpy.management.MakeFeatureLayer(shapefile_path, "polygon_layer")

        arcpy.management.SelectLayerByLocation("polygon_layer", "WITHIN_A_DISTANCE",
                                               compare_shapefile, "50 METERS", "NEW_SELECTION")
 
        # Step 3: Export selected polygons to a new shapefile ('county'_within50m_of_FuelSites.shp)
        arcpy.management.CopyFeatures("polygon_layer", output_shapefile)
        print(f"Successfully extracted {shapefile_name}_within50m_fuelsites_py.shp and saved to {shapefile_name}_within50m_fuelsites_py.shp")
    except Exception as e:
        print(f"Error processing {shapefiles}: {e}")
print("completed 'find_within50m_fuel_point'\n")

-----------------------------------------------------------------------------------------------------------------------------------------

def extract_fuel_point(root):
    ''' stage 4: 
    extract from the osm data all features that have fuel related attribute'''

import arcpy
import os
sep = os.path.sep
arcpy.env.overwriteOutput = True
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
origfolder = root + "01_Original_Data/OSM/shapefile/"
arcpy.env.workspace = origfolder

# Define file paths
output_folder   = root + "03_Results/fuel/fuel_onsite/"
sql_expression = """ "other_tags" LIKE '%fuel:diesel"=>"yes"%' """
print(sql_expression)
layer_name = "point_layer"
# List all shapefiles in the workspace
for shapefiles in sorted(arcpy.ListFeatureClasses("*point*")):
    # Loop through each shapefile in the directory
    shapefile_path = os.path.join(arcpy.env.workspace, shapefiles)

    try:
        # Get the first part of the shapefile name (before the first '_')
        shapefile_name = shapefiles.split('_')[0]
        point_shapefile = origfolder + shapefiles

        # Define the output shapefile path
        output_shapefile = os.path.join(output_folder, f"{shapefile_name}_fuelsites_frompoint_pt.shp")

        arcpy.management.MakeFeatureLayer(point_shapefile, layer_name)
        arcpy.management.SelectLayerByAttribute(layer_name, "NEW_SELECTION", sql_expression)

        selected_count = int(arcpy.management.GetCount(layer_name)[0])

        if selected_count >= 1:
            # Step 3: Export selected polygons to a new shapefile ('county'_fuelsites_frompoint_pt.shp)
            arcpy.management.CopyFeatures(layer_name, output_shapefile)

        print(f"Successfully selected {shapefiles} and saved to {shapefile_name}_fuelsites_frompoint_pt.shp")
        print(f"with",str(selected_count),"features")
    except Exception as e:
        print(f"Error processing {shapefiles}: {e}")
print("completed 'extract_fuel_point'")

-----------------------------------------------------------------------------------------------------------------------------------------

def extract_fuel_poly(root):
    ''' stage 3: 
    extract from the osm data all features that have fuel related attribute'''

import arcpy
import os
sep = os.path.sep
arcpy.env.overwriteOutput = True
root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
origfolder = root + "01_Original_Data/OSM/shapefile/"
arcpy.env.workspace = origfolder

# Define file paths
output_folder   = root + "03_Results/fuel/fuel_onsite/"
sql_expression = """ "amenity" LIKE '%fuel%' """
print(f"\n",sql_expression)
layer_name = "polygon_layer"
# List all shapefiles in the workspace
for shapefiles in sorted(arcpy.ListFeatureClasses("*polygon*")):
    # Loop through each shapefile in the directory
    shapefile_path = os.path.join(arcpy.env.workspace, shapefiles)

    try:
        # Get the first part of the shapefile name (before the first '_')
        shapefile_name = shapefiles.split('_')[0]

        polygon_shapefile = origfolder + shapefiles
        # Define the output shapefile path
        output_shapefile = os.path.join(output_folder, f"{shapefile_name}_fuelsites_frompoly_py.shp")

        arcpy.management.MakeFeatureLayer(polygon_shapefile, layer_name)
        arcpy.management.SelectLayerByAttribute(layer_name, "NEW_SELECTION", sql_expression)

        selected_count = int(arcpy.management.GetCount(layer_name)[0])

        if selected_count >= 1:
            # Step 3: Export selected polygons to a new shapefile ('county'_fuelsites_frompoly_py.shp)
            arcpy.management.CopyFeatures(layer_name, output_shapefile)

        print(f"Successfully selected {shapefiles} and saved to {shapefile_name}_fuelsites_frompoly_py.shp")
        print(f"with",str(selected_count),"features")
    except Exception as e:
        print(f"Error processing {shapefiles}: {e}")
print("completed 'extract_fuel_poly'\n")

-----------------------------------------------------------------------------------------------------------------------------------------

def combine_cont_land(root):
    ''' stage 2: 
    combine all the contaminated land features into one file england_wales '''

import arcpy
import os
arcpy.env.overwriteOutput = True
origfolder = root + "03_Results/contland/contland_within500m"
arcpy.env.workspace = origfolder
# Set the folder path
folder_path = root + "03_Results/contland"

# Define the path for the new empty shapefile (englandwales_contland_within500m.shp)
new_shapefile = os.path.join(folder_path, "englandwales_contland_within500m_py.shp")

# Define the reference shapefile to copy schema from (kent_within500m_of_ContLandSSite.shp)
reference_shapefile = os.path.join(origfolder, "kent_contland_within500m_py.shp")
print(reference_shapefile)

# Set the spatial reference EPSG:27700 (British National Grid)
spatial_ref_27700 = arcpy.SpatialReference(27700)

# Create an empty shapefile based on the reference shapefile schema with EPSG:27700
arcpy.management.CreateFeatureclass(folder_path, "englandwales_contland_within500m_py",
                                    "POLYGON", reference_shapefile,
                                    spatial_reference=spatial_ref_27700
)
print(f"Empty shapefile 'englandwales_contland_within500m_py.shp' created based on {reference_shapefile} with EPSG:27700")

# Loop through each shapefile and append to the new shapefile
for shapefiles in sorted(arcpy.ListFeatureClasses("*py*")):
    try:
        # Full path to the shapefile to append
        shapefile_path = os.path.join(origfolder, shapefiles)
        
        # Append the features from each shapefile to the new shapefile
        arcpy.management.Append(shapefile_path, new_shapefile, "NO_TEST")
        print(f"Appended {shapefiles}")
    except Exception as e:
        print(f"Error appending {shapefiles}: {e}")

# Add a new field 'Area_sq_km' to store the area values in square kilometers
arcpy.management.AddField(new_shapefile, "Area_sq_km", "DOUBLE")

# Calculate the area in square kilometers for each feature
arcpy.management.CalculateField(new_shapefile, "Area_sq_km", 
                                "!shape.area@SQUAREKILOMETERS!",
                                expression_type="PYTHON3")

print(f"\nArea in square km's calculated in 'Area_sq_km' for 'englandwales_contland_within500m_py.shp'")

# Delete features where the 'Area_sq_km' value is greater than 5
with arcpy.da.UpdateCursor(new_shapefile, ["Area_sq_km", "FID"]) as cursor:
    for row in cursor:
        if row[0] > 5:  
            # Delete the feature by its FID
            cursor.deleteRow()
    
print("\nDeletion of features completed")
print("completed 'combine_cont_land'")

-----------------------------------------------------------------------------------------------------------------------------------------

def find_within500m_contland(root):
    ''' stage 1: 
    extract from the osm data all features within 500m of the contaminated land point features '''

root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
import arcpy
import os
# Define file paths
output_folder = root + "03_Results/contland/contland_within500m"
origfolder = root + "01_Original_Data/OSM/shapefile/"
comparedata = root + "02_Cleaned_Data/ea_p2aspecialsites_pt.shp"
arcpy.env.workspace = origfolder
arcpy.env.overwriteOutput = True

# List all shapefiles in the workspace
for shapefiles in sorted(arcpy.ListFeatureClasses("*polygons*")):
    print("1: " + shapefiles)
    # Get the full path of the shapefile
    shapefile_path = os.path.join(origfolder, shapefiles)

    # Check if the shapefile is a polygon feature
    desc = arcpy.Describe(shapefile_path)
    if desc.shapeType == 'Polygon':
        try:
            # Get the first part of the shapefile name (before the first '_')
            shapefile_name = shapefiles.split('_')[0]

            polygon_shapefile = origfolder + shapefiles

            # Define the output shapefile path
            output_shapefile = os.path.join(output_folder, f"{shapefile_name}_contland_within500m_py.shp")

            arcpy.management.MakeFeatureLayer(shapefiles, "polygon_layer")
            # Select polygons that intersect with the buffer shapefile
            arcpy.SelectLayerByLocation_management("polygon_layer", "WITHIN_A_DISTANCE",
                                                   comparedata, "500 METERS", "NEW_SELECTION")

            # Step 3: Export selected polygons to a new shapefile ('county'_within500m_of_ContLandSSite.shp)
            arcpy.management.CopyFeatures("polygon_layer", output_shapefile)

            print(f"Successfully selected polygons from {shapefiles} and saved to {output_shapefile}")
        except Exception as e:
            print(f"Error processing {shapefiles}: {e}")
    arcpy.management.Delete("polygon_layer")
print("completed 'find_within500m_cont_land'")

-----------------------------------------------------------------------------------------------
# Running the master section
if __name__ == "__main__":

    import arcpy
    import os
    arcpy.env.overwriteOutput = True
    root = "E:/Complete_Archive/01_Employment/02_Employers/03_Martello/"
    arcpy.env.workspace = root + "01_Original_Data/OSM"

    # call extract fuel polygons
#    extract_fuel_from_points(root)

    # call extract fuel polygons
#    extract_fuel_poly(root)

    # call combine fuel polygons
#    combine_fuel_poly(root)

    # call find within500m contaminated land
#    find_within500m_contland(root)

    # call combine contaminated land
#    combine_cont_land(root)

    # call list the initial pbf files and the resultant exports etc
#    list_initial_and_results(root)

