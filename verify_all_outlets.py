
import ee
import pandas as pd
from pathlib import Path

PROJECT_ID = "uttarakhand-climate-research"

OUTLETS = {
    "Bhagirathi": 4120760950,
    "Alaknanda": 4120760960,
    "Ganga": 4120764080,
    "Yamuna": 4120751530,
    "Ramganga": 4120779220,
    "Kali_Sharda": 4120786950
}

ee.Initialize(project=PROJECT_ID)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

records = []

for river, basin_id in OUTLETS.items():

    print(f"\nChecking {river}...")

    feature = basins.filter(
        ee.Filter.eq("HYBAS_ID", basin_id)
    )

    if feature.size().getInfo() != 1:
        raise ValueError(
            f"Outlet missing or duplicated: {river}"
        )

    properties = feature.first().toDictionary([
        "HYBAS_ID",
        "NEXT_DOWN",
        "UP_AREA",
        "SUB_AREA",
        "MAIN_BAS"
    ]).getInfo()

    records.append({
        "river": river,
        **properties
    })

    print(properties)

df = pd.DataFrame(records)

# Check Devprayag branch connectivity.
bhagirathi = df.loc[
    df["river"] == "Bhagirathi",
    "NEXT_DOWN"
].iloc[0]

alaknanda = df.loc[
    df["river"] == "Alaknanda",
    "NEXT_DOWN"
].iloc[0]

if bhagirathi == alaknanda:
    print(
        "\nPASS: Bhagirathi and Alaknanda "
        "share a downstream subdivision."
    )
else:
    print(
        "\nWARNING: Devprayag connectivity "
        "requires investigation."
    )

output = Path(
    "data/processed/outlet_verification.csv"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(output, index=False)

print("\nSaved:", output)
print(
    "Note: River names and outlet locations "
    "still require independent verification."
)
