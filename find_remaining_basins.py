
import ee
import pandas as pd
from pathlib import Path

PROJECT_ID = "uttarakhand-climate-research"

ee.Initialize(project=PROJECT_ID)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# Approximate reference points for initial searches.
# These are NOT verified river outlets.
reference_points = {
    "Ganga": [78.53, 30.10],
    "Yamuna": [77.95, 30.45],
    "Ramganga": [79.15, 29.45],
    "Kali_Sharda": [80.35, 29.55]
}

records = []

for river, coordinates in reference_points.items():

    print(f"\nSearching {river}...")

    point = ee.Geometry.Point(coordinates)

    # Search subdivisions within 15 km.
    search_area = point.buffer(15000)

    candidates = basins.filterBounds(search_area)

    count = candidates.size().getInfo()

    print("Candidate subdivisions:", count)

    properties = [
        "HYBAS_ID",
        "NEXT_DOWN",
        "SUB_AREA",
        "UP_AREA",
        "MAIN_BAS"
    ]

    result = candidates.map(
        lambda feature: ee.Feature(
            None,
            feature.toDictionary(properties)
        )
    ).getInfo()

    for feature in result["features"]:

        p = feature["properties"]

        records.append({
            "river": river,
            "reference_lon": coordinates[0],
            "reference_lat": coordinates[1],
            **p
        })

df = pd.DataFrame(records)

df = df.sort_values(
    ["river", "UP_AREA"],
    ascending=[True, False]
)

output = Path(
    "data/processed/remaining_basin_candidates.csv"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(output, index=False)

print("\nSaved:", output)

for river, group in df.groupby("river"):

    print(f"\n{river} — largest candidates:")

    print(
        group[
            ["HYBAS_ID", "NEXT_DOWN", "UP_AREA"]
        ].head(5).to_string(index=False)
    )
