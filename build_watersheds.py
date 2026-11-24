
import ee
import json
from pathlib import Path
from collections import defaultdict, deque

# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ID = "uttarakhand-climate-research"

OUTLETS = {
    "Bhagirathi": 4120760950,
    "Alaknanda": 4120760960
}

OUTPUT_DIR = Path("data/raw/basin_boundaries")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 500

ee.Initialize(project=PROJECT_ID)

print("Earth Engine connected successfully!")

# ==========================================
# 2. LOAD HYDROBASINS
# ==========================================

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# This rectangle is a search window,
# NOT a validated watershed boundary.
search_region = ee.Geometry.Rectangle([
    77.5, 29.8, 80.9, 31.6
])

network = basins.filterBounds(search_region)

count = network.size().getInfo()

print(f"Candidate subdivisions: {count}")

# ==========================================
# 3. DOWNLOAD ATTRIBUTES IN BATCHES
# ==========================================

properties = [
    "HYBAS_ID",
    "NEXT_DOWN",
    "SUB_AREA",
    "UP_AREA"
]

# Remove geometries from attribute requests.
attribute_network = network.map(
    lambda feature: ee.Feature(
        None,
        feature.toDictionary(properties)
    )
)

features = []

for offset in range(0, count, BATCH_SIZE):

    batch = attribute_network.toList(
        BATCH_SIZE,
        offset
    )

    result = batch.getInfo()

    features.extend(result)

    print(
        f"Loaded {len(features)} / {count}"
    )

# ==========================================
# 4. BUILD UPSTREAM CONNECTIONS
# ==========================================

upstream = defaultdict(list)
attributes = {}

for feature in features:

    p = feature["properties"]

    basin_id = int(p["HYBAS_ID"])
    next_down = int(p["NEXT_DOWN"])

    attributes[basin_id] = p

    upstream[next_down].append(basin_id)

print("Drainage network constructed.")

# ==========================================
# 5. TRACE UPSTREAM WATERSHEDS
# ==========================================

def trace_upstream(outlet_id):

    visited = set()
    queue = deque([outlet_id])

    while queue:

        current = queue.popleft()

        if current in visited:
            continue

        visited.add(current)

        for parent in upstream.get(current, []):

            if parent not in visited:
                queue.append(parent)

    return visited


# ==========================================
# 6. VALIDATE AND EXPORT
# ==========================================

all_results = {}

for river, outlet_id in OUTLETS.items():

    print(f"\nProcessing {river}...")

    if outlet_id not in attributes:
        raise ValueError(
            f"Outlet {outlet_id} not found "
            "inside the search region."
        )

    ids = trace_upstream(outlet_id)

    print("Upstream subdivisions:", len(ids))

    # Compare the sum of subdivision areas
    # with the official upstream area.
    summed_area = sum(
        float(attributes[i]["SUB_AREA"])
        for i in ids
    )

    expected_area = float(
        attributes[outlet_id]["UP_AREA"]
    )

    difference_pct = (
        abs(summed_area - expected_area)
        / expected_area
        * 100
    )

    print(
        f"Summed area: {summed_area:.2f} km2"
    )

    print(
        f"Official UP_AREA: {expected_area:.2f} km2"
    )

    print(
        f"Area difference: {difference_pct:.2f}%"
    )

    # A significant difference may indicate
    # missing upstream subdivisions.
    if difference_pct > 2:

        print(
            "WARNING: Incomplete upstream network "
            "or area mismatch."
        )

        print(
            "Boundary will NOT be exported "
            "as a complete watershed."
        )

        continue

    selected = basins.filter(
        ee.Filter.inList(
            "HYBAS_ID",
            list(ids)
        )
    )

    # Union of upstream subdivisions.
    geometry = selected.geometry(
        maxError=100
    )

    feature = ee.Feature(
        geometry,
        {
            "basin_name": river,
            "outlet_id": outlet_id,
            "upstream_area_km2": expected_area
        }
    )

    output_file = (
        OUTPUT_DIR /
        f"{river.lower()}_candidate.geojson"
    )

    geojson_feature = feature.getInfo()

    with open(output_file, "w") as f:

        json.dump(
            {
                "type": "FeatureCollection",
                "features": [geojson_feature]
            },
            f,
            indent=2
        )

    all_results[river] = {
        "outlet_id": outlet_id,
        "subdivisions": len(ids),
        "official_area_km2": expected_area,
        "summed_area_km2": summed_area,
        "difference_pct": difference_pct,
        "file": str(output_file)
    }

    print("Candidate boundary saved:", output_file)

# ==========================================
# 7. SAVE VALIDATION REPORT
# ==========================================

report_path = (
    OUTPUT_DIR / "watershed_validation.json"
)

with open(report_path, "w") as f:
    json.dump(
        all_results,
        f,
        indent=2
    )

print("\n================================")
print("PROCESSING FINISHED")
print("================================")

print("Validation report:", report_path)

print(
    "Candidate watersheds exported:",
    len(all_results)
)

print(
    "Verify boundaries against the river "
    "network before research use."
)
