
import ee
import pandas as pd
from pathlib import Path

# =====================================
# CONFIGURATION
# =====================================

PROJECT_ID = "uttarakhand-climate-research"

START_YEAR = 2001
END_YEAR = 2025

OUTPUT = Path(
    "data/raw/modis/uttarakhand_snow_2001_2025.csv"
)

# =====================================
# INITIALIZE GOOGLE EARTH ENGINE
# =====================================

ee.Initialize(project=PROJECT_ID)

# Temporary test rectangle.
# NOT the actual Uttarakhand boundary.
region = ee.Geometry.Rectangle([
    77.5, 28.7, 81.1, 31.5
])

# =====================================
# LOAD NASA MODIS SNOW DATA
# =====================================

modis = (
    ee.ImageCollection("MODIS/061/MOD10A1")
    .filterDate("2001-01-01", "2026-01-01")
    .filterBounds(region)
)

# =====================================
# QUALITY CONTROL
# =====================================

def process_image(image):
    ndsi = image.select("NDSI_Snow_Cover")
    qa = image.select("NDSI_Snow_Cover_Basic_QA")

    valid = (
        ndsi.gte(0)
        .And(ndsi.lte(100))
        .And(qa.lte(1))
    )

    snow = (
        ndsi.gte(50)
        .updateMask(valid)
        .rename("snow")
    )

    return snow.copyProperties(
        image, ["system:time_start"]
    )

daily_snow = modis.map(process_image)

# =====================================
# MONTHLY SNOW STATISTICS
# =====================================

def get_monthly_snow(year, month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, "month")

    collection = daily_snow.filterDate(start, end)

    snow_frequency = collection.mean()

    snow_area = (
        snow_frequency
        .multiply(ee.Image.pixelArea())
        .divide(1e6)
    )

    result = snow_area.reduceRegion(
        reducer=ee.Reducer.sum(),
        geometry=region,
        scale=500,
        maxPixels=1e10,
        tileScale=4
    )

    return ee.Feature(None, {
        "year": year,
        "month": month,
        "date": start.format("YYYY-MM"),
        "snow_area_km2": result.get("snow"),
        "image_count": collection.size()
    })

# =====================================
# DOWNLOAD IN YEARLY BATCHES
# =====================================

OUTPUT.parent.mkdir(
    parents=True, exist_ok=True
)

all_records = []

for year in range(START_YEAR, END_YEAR + 1):
    print(f"Processing {year}...")

    features = ee.FeatureCollection([
        get_monthly_snow(year, month)
        for month in range(1, 13)
    ])

    data = features.getInfo()

    for feature in data["features"]:
        all_records.append(
            feature["properties"]
        )

    print(f"Completed {year}")

# =====================================
# SAVE CSV
# =====================================

df = pd.DataFrame(all_records)

df = df.sort_values(
    ["year", "month"]
)

df.to_csv(OUTPUT, index=False)

print("\nDownload complete!")
print(f"Saved to: {OUTPUT}")
print(f"Total records: {len(df)}")
print(df.head())
