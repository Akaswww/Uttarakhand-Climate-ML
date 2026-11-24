
from pathlib import Path
import pandas as pd
import numpy as np

INPUT = Path(
    "data/processed/cwc/cwc_cleaned_flagged.csv"
)

OUTPUT = Path("data/reports/cwc")
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT)

print("Available columns:")
print(df.columns.tolist())

print("\nTotal records:", len(df))
print("\nMissing values:")
print(df.isna().sum())

# Update these names after inspecting the
# actual cleaned CSV column structure.

# Actual column names from the CWC dataset

STATION_COL = "Station"
TIME_COL = "timestamp"
FLOW_COL = "discharge_clean_m3s"


required = [STATION_COL, TIME_COL, FLOW_COL]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(
        f"Column names need adjustment: {missing}"
    )

df[TIME_COL] = pd.to_datetime(
    df[TIME_COL],
    errors="coerce"
)

df[FLOW_COL] = pd.to_numeric(
    df[FLOW_COL],
    errors="coerce"
)

# Sort observations chronologically.
df = df.sort_values([STATION_COL, TIME_COL])

# Calculate gaps between consecutive observations.
df["interval_minutes"] = (
    df.groupby(STATION_COL)[TIME_COL]
    .diff()
    .dt.total_seconds()
    .div(60)
)

# Preliminary flag for gaps longer than
# the expected 15-minute interval.
df["gap_gt_15min"] = (
    df["interval_minutes"] > 15
)

# Flag zero and extreme positive readings.
df["zero_discharge"] = df[FLOW_COL].eq(0)

station_reports = []
monthly_reports = []

for station, group in df.groupby(STATION_COL):
    valid = group[FLOW_COL].dropna()

    positive = valid[valid > 0]

    # Descriptive high-value flag, not automatic
    # removal of genuine flood observations.
    q99 = (
        positive.quantile(0.99)
        if len(positive) else np.nan
    )

    extreme_count = (
        int((valid > q99).sum())
        if pd.notna(q99) else 0
    )

    station_reports.append({
        "station": station,
        "total_records": len(group),
        "valid_records": int(valid.count()),
        "missing_cleaned_values": int(
            group[FLOW_COL].isna().sum()
        ),
        "zero_readings": int(
            group["zero_discharge"].sum()
        ),
        "gaps_gt_15min": int(
            group["gap_gt_15min"].sum()
        ),
        "high_value_flags": extreme_count,
        "first_timestamp": group[TIME_COL].min(),
        "last_timestamp": group[TIME_COL].max()
    })

    group = group.copy()
    group["month"] = group[TIME_COL].dt.to_period("M")

    for month, monthly in group.groupby("month"):
        start = month.start_time
        end = month.end_time

        expected = int(
            ((end - start).total_seconds() + 1)
            / (15 * 60)
        )

        valid_count = monthly[FLOW_COL].notna().sum()

        completeness = (
            valid_count / expected * 100
            if expected else np.nan
        )

        monthly_reports.append({
            "station": station,
            "month": str(month),
            "expected_15min_readings": expected,
            "recorded_readings": len(monthly),
            "valid_readings": int(valid_count),
            "completeness_pct": completeness,
            "mean_discharge_m3s": (
                monthly[FLOW_COL].mean()
            )
        })

station_df = pd.DataFrame(station_reports)
monthly_df = pd.DataFrame(monthly_reports)

station_df.to_csv(
    OUTPUT / "station_evaluation.csv",
    index=False
)

monthly_df.to_csv(
    OUTPUT / "monthly_completeness.csv",
    index=False
)

print("\nStation evaluation:")
print(station_df.to_string(index=False))

print("\nMonthly completeness summary:")
print(monthly_df["completeness_pct"].describe())

print("\nReports saved to:", OUTPUT)
