# In qgis, set up so python can run in the python console. add the pbf files here: E:\Complete_Archive\01_Employment\02_Employers\03_Martello\01_Original_Data\AutoDownload and then export the points (save with the name appended with 'pt') and multipolygons (save with the name appended with 'py')

import os
from qgis.core import (
    QgsVectorLayer,
    QgsProject,
    QgsVectorFileWriter,
    QgsProcessingFeatureSourceDefinition
)
import processing

import requests

download_dir = r"E:\Complete_Archive\01_Employment\02_Employers\07_GDL\01_Data\01_Original\OSM\01_Source"
base_url = "https://download.geofabrik.de/europe/united-kingdom/england/"
# base_url = "https://download.geofabrik.de/europe/united-kingdom/scotland/"
# base_url = "https://download.geofabrik.de/europe/united-kingdom/wales/"
base_url = "https://download.geofabrik.de/europe/united-kingdom/"
file_keywords = ["wales-latest"]

# Ensure the download directory exists
os.makedirs(download_dir, exist_ok=True)

# Fetch the list of files from the server
response = requests.get(base_url)
if response.status_code == 200:
    # Parse the HTML content to extract file names
    lines = response.text.splitlines()
    for line in lines:
        if all(keyword in line for keyword in file_keywords):
            # Extract the file name from the href attribute
            start_index = line.find('href="') + len('href="')
            end_index = line.find('.osm.pbf') + len('.osm.pbf')
            file_name = line[start_index:end_index]
            
            # Construct the full URL and local file path
            file_url = base_url + file_name
            tempfilename = file_name.replace("-latest", "_geofabrik_all_nosubset")
            file_path = os.path.join(download_dir, file_name)
            
            # Download the file if it doesn't already exist
            if not os.path.exists(file_path):
                if line[end_index:end_index+4] != ".md5":
                    print(f"Downloading {file_name}...")
                    file_response = requests.get(file_url, stream=True)
                    if file_response.status_code == 200:
                        with open(file_path, 'wb') as file:
                            for chunk in file_response.iter_content(chunk_size=8192):
                                if chunk:
                                    file.write(chunk)
                        print(f"..  to {file_path}")
                    else:
                        print(f"Failed to download {file_name}. Status code: {file_response.status_code}")
                else:
                    print(f"{file_name} already exists. Skipping download.")

else:
    print(f"Failed to retrieve file list. Status code: {response.status_code}")

print("Finished 'Download pbf files from geofabrik'")
