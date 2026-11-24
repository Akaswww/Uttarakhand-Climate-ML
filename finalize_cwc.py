
from pathlib import Path
import numpy as np
import pandas as pd

INPUT = Path("data/processed/cwc/cwc_cleaned_flagged.csv")
OUTPUT = Path("data/processed/cwc")
REPORTS = Path("data/reports/cwc")

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

# Preliminary quality threshold
MIN_COVERAGE = 90.0
EXPECTED_INTERVAL = "15min"

df = pd.read_csv(INPUT)

df["timestamp"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
)
df["discharge_clean_m3s"] = pd.to_numeric(
    df["discharge_clean_m3s"], errors="coerce"
)

df = df.dropna(subset=["Station", "timestamp"])
df = df.sort_values(["Station", "timestamp"])

if df.duplicated(["Station", "timestamp"]).any():
    raise ValueError("Duplicate station timestamps found.")

results = []

for station, group in df.groupby("Station"):
    group = group.set_index("timestamp").sort_index()

    # Put readings onto a regular 15-minute grid.
    # Missing intervals remain NaN.
    regular = group["discharge_clean_m3s"].resample(
        EXPECTED_INTERVAL
    ).mean()

    for month, values in regular.groupby(
        regular.index.to_period("M")
    ):
        start = month.start_time
        end = (month + 1).start_time

        expected = pd.date_range(
            start, end, freq=EXPECTED_INTERVAL,
            inclusive="left"
        )

        aligned = values.reindex(expected)
        valid_count = int(aligned.notna().sum())
        expected_count = len(expected)

        coverage = 100 * valid_count / expected_count

        # Do not interpolate missing discharge.
        # Average valid equal-duration slots only.
        monthly_mean = (
            float(aligned.mean())
            if valid_count > 0 else np.nan
        )

        results.append({
            "station": station,
            "date": str(month),
            "expected_readings": expected_count,
            "valid_readings": valid_count,
            "coverage_pct": round(coverage, 2),
            "monthly_mean_discharge_m3s": monthly_mean,
            "zero_readings": int(aligned.eq(0).sum()),
            "qc_pass": coverage >= MIN_COVERAGE
        })

monthly = pd.DataFrame(results)

monthly["discharge_for_analysis_m3s"] = (
    monthly["monthly_mean_discharge_m3s"].where(
        monthly["qc_pass"]
    )
)

monthly.to_csv(
    OUTPUT / "monthly_discharge_qc_2022_2025.csv",
    index=False
)

monthly[~monthly["qc_pass"]].to_csv(
    REPORTS / "excluded_cwc_months.csv",
    index=False
)

print("\nFinal CWC QC completed!")
print("Total station-months:", len(monthly))
print("Passed:", int(monthly["qc_pass"].sum()))
print("Excluded:", int((~monthly["qc_pass"]).sum()))
print("\nSaved:", OUTPUT / "monthly_discharge_qc_2022_2025.csv")
