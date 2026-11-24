
from pathlib import Path
import shutil
import pandas as pd

# Project directories
RAW_CWC = Path("data/raw/cwc")
ARCHIVE = Path("data/archive/cwc")
PROCESSED = Path("data/processed")

ARCHIVE.mkdir(parents=True, exist_ok=True)

# 1. Archive original CWC files
if RAW_CWC.exists():
    for file in RAW_CWC.iterdir():
        if file.is_file():
            destination = ARCHIVE / file.name

            if destination.exists():
                print(f"Already archived: {file.name}")
                continue

            shutil.move(str(file), str(destination))
            print(f"Archived: {file.name}")

# 2. Remove CWC columns from merged datasets
cwc_columns = {
    "river_discharge",
    "discharge",
    "discharge_m3s",
    "river_flow",
    "flow_m3s",
    "cwc_discharge"
}

for file in PROCESSED.glob("*.csv"):
    # Do not modify standalone CWC datasets
    if "cwc" in file.name.lower() or "discharge" in file.name.lower():
        continue

    df = pd.read_csv(file)

    columns_to_remove = [
        col for col in df.columns
        if col.lower() in cwc_columns
    ]

    if columns_to_remove:
        backup = file.with_suffix(".backup.csv")
        shutil.copy2(file, backup)

        df = df.drop(columns=columns_to_remove)
        df.to_csv(file, index=False)

        print(f"Updated: {file.name}")
        print("Removed columns:", columns_to_remove)

print("\nCWC excluded from active research.")
print("Original files preserved in:", ARCHIVE)
