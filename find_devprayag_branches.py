
import ee
import pandas as pd
from pathlib import Path

ee.Initialize(project="uttarakhand-climate-research")

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# Search area around Devprayag.
# Approximate location, NOT a verified outlet.
devprayag = ee.Geometry.Point([78.598, 30.146])
search_area = devprayag.buffer(20000)

candidates = basins.filterBounds(search_area)

print("Fetching nearby HydroBASINS subdivisions...")

properties = [
    "HYBAS_ID",
    "NEXT_DOWN",
    "UP_AREA",
    "SUB_AREA",
    "MAIN_BAS",
    "PFAF_ID"
]

data = candidates.select(properties).getInfo()

records = [
    feature["properties"]
    for feature in data["features"]
]

df = pd.DataFrame(records)

df = df.sort_values(
    "UP_AREA",
    ascending=False
)

output = Path("data/processed/devprayag_candidates.csv")
output.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output, index=False)

print("\nNearby subdivisions:")
print(df.to_string(index=False))

print("\nSaved:", output)
