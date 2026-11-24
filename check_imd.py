
from pathlib import Path
import xarray as xr
import re

folder = Path("data/raw/imd")
files = sorted(folder.glob("*.nc"))

print("Total NetCDF files:", len(files))

years = []

for file in files:
    match = re.search(r"ind(\d{4})", file.name)
    if match:
        years.append(int(match.group(1)))

expected = set(range(2001, 2026))
missing = sorted(expected - set(years))

print("Years found:", sorted(years))
print("Missing years:", missing)

if not files:
    raise FileNotFoundError("No NetCDF files found.")

ds = xr.open_dataset(files[0])

print("\nDataset structure:")
print(ds)

print("\nRainfall variables:")
print(list(ds.data_vars))

print("\nCoordinates:")
print(list(ds.coords))


print("\nRainfall variable attributes:")
print(ds["RAINFALL"].attrs)

print("\nRainfall encoding:")
print(ds["RAINFALL"].encoding)

print("\nDaily rainfall statistics:")

import numpy as np

rain = ds["RAINFALL"].isel(TIME=0)

print("\nDaily rainfall statistics:")
print("Minimum:", float(rain.min(skipna=True).values))
print("Maximum:", float(rain.max(skipna=True).values))
print("Mean:", float(rain.mean(skipna=True).values))
print("Missing cells:", int(rain.isnull().sum().values))

print("\nTime range:")
print(ds["TIME"].values[0])
print(ds["TIME"].values[-1])


print("\nTime range:")
print(ds["TIME"].values[0])
print(ds["TIME"].values[-1])


ds.close()
