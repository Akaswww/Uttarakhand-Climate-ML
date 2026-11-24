
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

INPUT = Path(
    "data/processed/six_rivers_snow_2001_2025.csv"
)
OUTPUT = Path("outputs/figures")
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT, parse_dates=["date"])

# Preliminary quality threshold.
# This must be sensitivity-tested.
df["usable"] = df["observation_coverage_pct"] >= 70

print("Total records:", len(df))
print("Usable records:", df["usable"].sum())

for basin, group in df.groupby("basin_name"):
    group = group.sort_values("date")

    plt.figure(figsize=(12, 5))

    plt.plot(
        group["date"],
        group["snow_fraction_pct"],
        alpha=0.25,
        label="All observations"
    )

    good = group[group["usable"]]

    plt.scatter(
        good["date"],
        good["snow_fraction_pct"],
        s=9,
        label="Coverage >= 70%"
    )

    plt.title(f"{basin}: MODIS Snow Cover (2001-2025)")
    plt.xlabel("Year")
    plt.ylabel("Observed snow fraction (%)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    filename = OUTPUT / f"{basin}_snow.png"
    plt.savefig(filename, dpi=300)
    plt.close()

    print("Saved:", filename)

print("Initial graphs completed.")
