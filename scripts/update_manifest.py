import os
import json

folder = "screens/"

with open("manifest.json", "r") as file:
    manifest = json.load(file)

current_screens = [entry["screen"] for entry in manifest["screens"]]
missing_screens = [file for file in os.listdir(folder) if file.lower().endswith(".gif") and f"{folder}{file}" not in current_screens]


for screen in missing_screens:
    entry = {
        'visible': True,
        'static': False,
        'screen': f"{folder}{screen}"
    }
    manifest['screens'].append(entry)


with open('manifest.json', "w") as f:
    json.dump(manifest, f, indent=4)