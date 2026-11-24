
import ee
import json
import pandas as pd
from pathlib import Path

PROJECT_ID = "uttarakhand-climate-research"

BASIN_DIR = Path("data/raw/basin_boundaries")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FILES = {
    "Bhagirathi": "bhagirathi_clean.geojson",
    "Alaknanda": "alaknanda_clean.geojson",
    "Ganga": "ganga_candidate.geojson",
    "Yamuna": "yamuna_candidate.geojson",
    "Ramganga": "ramganga_candidate.geojson",
    "Kali_Sharda": "kali_sharda_candidate.geojson"
}

START_YEAR = 2001
END_YEAR = 2025

ee.Initialize(project=PROJECT_ID)

# Load six candidate watershed geometries
features = []

for name, filename in FILES.items():
    path = BASIN_DIR / filename

    with open(path) as f:
        data = json.load(f)

    geometry = data["features"][0]["geometry"]

    features.append(
        ee.Feature(
            ee.Geometry(geometry),
            {"basin_name": name}
        )
    )

basins = ee.FeatureCollection(features)

# NASA MODIS Terra daily snow product
modis = (
    ee.ImageCollection("MODIS/061/MOD10A1")
    .filterDate("2001-01-01", "2026-01-01")
    .filterBounds(basins.geometry())
)

def process_daily(image):
    ndsi = image.select("NDSI_Snow_Cover")
    qa = image.select("NDSI_Snow_Cover_Basic_QA")

    valid = (
        ndsi.gte(0)
        .And(ndsi.lte(100))
        .And(qa.lte(1))
    )

    snow = (
        ndsi.gte(50)
        .And(valid)
        .unmask(0)
        .rename("snow")
    )

    observed = valid.unmask(0).rename("observed")

    return snow.addBands(observed).copyProperties(
        image, ["system:time_start"]
    )

daily = modis.map(process_daily)


def extract_month(year, month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, "month")

    subset = daily.filterDate(start, end)
    count = subset.size()

    pixel_area = ee.Image.pixelArea().divide(1e6)

    # Monthly mean daily area
    # with detected snow and valid observations.
    means = subset.mean()

    snow_area = (
        means.select("snow")
        .multiply(pixel_area)
        .rename("snow_area_km2")
    )

    observed_area = (
        means.select("observed")
        .multiply(pixel_area)
        .rename("observed_area_km2")
    )

    combined = snow_area.addBands(observed_area)

    stats = combined.reduceRegions(
        collection=basins,
        reducer=ee.Reducer.sum(),
        scale=500,
        tileScale=4
    )

    def format_feature(feature):
        snow = ee.Number(
            feature.get("snow_area_km2")
        )
        observed = ee.Number(
            feature.get("observed_area_km2")
        )

        basin_area = (
            feature.geometry().area(1).divide(1e6)
        )

        snow_fraction = ee.Algorithms.If(
            observed.gt(0),
            snow.divide(observed).multiply(100),
            None
        )

        coverage = (
            observed.divide(basin_area).multiply(100)
        )

        return ee.Feature(None, {
            "basin_name": feature.get("basin_name"),
            "year": year,
            "month": month,
            "date": start.format("YYYY-MM"),
            "snow_area_km2": snow,
            "observed_area_km2": observed,
            "basin_area_km2": basin_area,
            "snow_fraction_pct": snow_fraction,
            "observation_coverage_pct": coverage,
            "image_count": count
        })

    return stats.map(format_feature)


records = []

for year in range(START_YEAR, END_YEAR + 1):
    print(f"Processing {year}...", flush=True)

    months = [
        extract_month(year, month)
        for month in range(1, 13)
    ]

    yearly = ee.FeatureCollection(months).flatten()
    result = yearly.getInfo()

    year_records = [
        f["properties"]
        for f in result["features"]
    ]

    records.extend(year_records)

    # Save progress every year
    output = (
        OUTPUT_DIR /
        "six_rivers_snow_2001_2025.csv"
    )

    pd.DataFrame(records).to_csv(
        output,
        index=False
    )

    print(
        f"Completed {year}: "
        f"{len(year_records)} records",
        flush=True
    )

df = pd.DataFrame(records)

df = df.sort_values(
    ["basin_name", "year", "month"]
)

df.to_csv(output, index=False)

print("\nExtraction complete!")
print("Total records:", len(df))
print("Saved:", output)
