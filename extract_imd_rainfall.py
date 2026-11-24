
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd
import xarray as xr

from shapely.geometry import shape, box
from shapely.ops import transform
from pyproj import Transformer

# ==========================================
# CONFIGURATION
# ==========================================

IMD_DIR = Path("data/raw/imd")
BASIN_DIR = Path("data/raw/basin_boundaries")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = OUTPUT_DIR / (
    "six_rivers_imd_rainfall_2001_2025.csv"
)

FILES = {
    "Bhagirathi": "bhagirathi_clean.geojson",
    "Alaknanda": "alaknanda_clean.geojson",
    "Ganga": "ganga_candidate.geojson",
    "Yamuna": "yamuna_candidate.geojson",
    "Ramganga": "ramganga_candidate.geojson",
    "Kali_Sharda": "kali_sharda_candidate.geojson"
}

YEARS = range(2001, 2026)

# IMD grid resolution in degrees
GRID_SIZE = 0.25

# ==========================================
# LOAD BASIN GEOMETRIES
# ==========================================

basins = {}

for name, filename in FILES.items():
    path = BASIN_DIR / filename

    if not path.exists():
        raise FileNotFoundError(path)

    with open(path) as f:
        data = json.load(f)

    geometry = shape(
        data["features"][0]["geometry"]
    )

    if not geometry.is_valid:
        raise ValueError(
            f"Invalid basin geometry: {name}"
        )

    basins[name] = geometry

print("Loaded six basin boundaries.")

# ==========================================
# CHECK YEARLY FILES
# ==========================================

year_files = {}

for path in IMD_DIR.glob("*.nc"):
    match = re.search(r"ind(\d{4})", path.name)

    if match:
        year = int(match.group(1))

        if year in year_files:
            raise ValueError(
                f"Duplicate IMD year: {year}"
            )

        year_files[year] = path

missing = sorted(set(YEARS) - set(year_files))

if missing:
    raise FileNotFoundError(
        f"Missing IMD years: {missing}"
    )

print("All 25 IMD files found.")

# ==========================================
# AREA-WEIGHTED GRID INTERSECTION
# ==========================================

# Use an equal-area projection for
# grid-cell intersection weights.
# EPSG:6933 is a global equal-area CRS.

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:6933",
    always_xy=True
)

def project_geometry(geometry):
    return transform(
        transformer.transform,
        geometry
    )

projected_basins = {
    name: project_geometry(geom)
    for name, geom in basins.items()
}

def build_weights(latitudes, longitudes):
    """
    Calculate the fraction of each IMD
    grid cell intersecting each basin.

    Returns area weights in square metres.
    """
    weights = {}

    for name, basin in projected_basins.items():
        w = np.zeros(
            (len(latitudes), len(longitudes)),
            dtype=np.float64
        )

        for i, lat in enumerate(latitudes):
            for j, lon in enumerate(longitudes):

                # IMD coordinates are treated
                # as grid-cell centres.
                cell = box(
                    lon - GRID_SIZE / 2,
                    lat - GRID_SIZE / 2,
                    lon + GRID_SIZE / 2,
                    lat + GRID_SIZE / 2
                )

                projected_cell = project_geometry(cell)

                if not basin.intersects(projected_cell):
                    continue

                intersection = basin.intersection(
                    projected_cell
                )

                w[i, j] = intersection.area

        weights[name] = w

        print(
            f"{name}: "
            f"{np.count_nonzero(w)} intersecting cells"
        )

    return weights

# ==========================================
# PROCESS RAINFALL DATA
# ==========================================

records = []
weights = None
reference_lat = None
reference_lon = None

for year in YEARS:
    print(f"\nProcessing {year}...", flush=True)

    with xr.open_dataset(
        year_files[year],
        engine="netcdf4"
    ) as ds:

        required = [
            "RAINFALL",
            "TIME",
            "LATITUDE",
            "LONGITUDE"
        ]

        for field in required:
            if field not in ds:
                raise ValueError(
                    f"Missing variable: {field}"
                )

        latitudes = ds["LATITUDE"].values
        longitudes = ds["LONGITUDE"].values

        if weights is None:
            weights = build_weights(
                latitudes, longitudes
            )

            reference_lat = latitudes.copy()
            reference_lon = longitudes.copy()

        else:
            if (
                not np.array_equal(
                    reference_lat, latitudes
                )
                or not np.array_equal(
                    reference_lon, longitudes
                )
            ):
                raise ValueError(
                    f"IMD grid changed in {year}"
                )

        rainfall = ds["RAINFALL"]

        if rainfall.attrs.get("units") != "mm":
            raise ValueError(
                f"Unexpected rainfall units: {year}"
            )

        # xarray normally decodes -999 as NaN.
        # Also explicitly reject negative values.
        rainfall = rainfall.where(
            rainfall >= 0
        )

        # Group daily observations by month.
        for month in range(1, 13):
            monthly = rainfall.sel(
                TIME=rainfall.TIME.dt.month == month
            )

            daily_values = monthly.values

            # Number of valid days at each cell
            valid_days = np.sum(
                np.isfinite(daily_values),
                axis=0
            )

            days_in_month = daily_values.shape[0]

            # Require every day to be valid
            # for an exact monthly total.
            complete_cells = (
                valid_days == days_in_month
            )

            # Sum daily rainfall into monthly mm.
            monthly_total = np.nansum(
                daily_values,
                axis=0
            )

            monthly_total = np.where(
                complete_cells,
                monthly_total,
                np.nan
            )

            for name, w in weights.items():
                valid = (
                    np.isfinite(monthly_total)
                    & (w > 0)
                )

                valid_area = np.sum(w[valid])
                basin_area = np.sum(w)

                coverage = (
                    valid_area / basin_area * 100
                    if basin_area > 0 else 0
                )

                if valid_area > 0:
                    basin_rainfall = (
                        np.sum(
                            monthly_total[valid] * w[valid]
                        ) / valid_area
                    )
                else:
                    basin_rainfall = np.nan

                records.append({
                    "basin_name": name,
                    "year": year,
                    "month": month,
                    "date": f"{year}-{month:02d}",
                    "imd_rainfall_mm": basin_rainfall,
                    "valid_area_pct": coverage,
                    "valid_grid_cells": int(
                        np.count_nonzero(valid)
                    ),
                    "intersecting_grid_cells": int(
                        np.count_nonzero(w)
                    )
                })

    # Save completed years
    pd.DataFrame(records).to_csv(
        OUTPUT,
        index=False
    )

    print(f"Completed {year}", flush=True)

# ==========================================
# FINAL VALIDATION
# ==========================================

df = pd.DataFrame(records)

df = df.sort_values(
    ["basin_name", "year", "month"]
)

assert len(df) == 1800, (
    f"Expected 1800 rows, got {len(df)}"
)

assert not df.duplicated(
    ["basin_name", "date"]
).any(), "Duplicate basin-month records"

df.to_csv(OUTPUT, index=False)

print("\nIMD extraction complete!")
print("Total records:", len(df))
print("Missing rainfall:", df["imd_rainfall_mm"].isna().sum())
print("Saved:", OUTPUT)
