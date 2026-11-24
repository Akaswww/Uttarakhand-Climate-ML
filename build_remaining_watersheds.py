
import ee
import json
from pathlib import Path
from collections import defaultdict, deque

from shapely.geometry import shape, mapping
from shapely.validation import make_valid
from shapely.ops import unary_union
from pyproj import Geod

PROJECT_ID = "uttarakhand-climate-research"

# Candidate outlets: NOT independently verified.
OUTLETS = {
    "ganga": 4120764080,
    "yamuna": 4120751530,
    "ramganga": 4120779220,
    "kali_sharda": 4120786950,
}

OUTPUT_DIR = Path("data/raw/basin_boundaries")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 300
GEOD = Geod(ellps="WGS84")

ee.Initialize(project=PROJECT_ID)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# Broad search region, not a final basin boundary.
search_region = ee.Geometry.Rectangle(
    [76.5, 28.0, 82.5, 32.5]
)

network = basins.filterBounds(search_region)

properties = [
    "HYBAS_ID",
    "NEXT_DOWN",
    "SUB_AREA",
    "UP_AREA",
]

attributes_only = network.map(
    lambda f: ee.Feature(
        None, f.toDictionary(properties)
    )
)

count = attributes_only.size().getInfo()
print("Candidate subdivisions:", count)

records = []

for offset in range(0, count, BATCH_SIZE):
    batch = attributes_only.toList(
        BATCH_SIZE, offset
    ).getInfo()

    records.extend(
        item["properties"] for item in batch
    )

    print(f"Loaded {len(records)} / {count}")

upstream = defaultdict(list)
attributes = {}

for p in records:
    basin_id = int(p["HYBAS_ID"])
    downstream_id = int(p["NEXT_DOWN"])

    attributes[basin_id] = p
    upstream[downstream_id].append(basin_id)


def trace_upstream(outlet):
    visited = set()
    queue = deque([outlet])

    while queue:
        current = queue.popleft()

        if current in visited:
            continue

        visited.add(current)

        queue.extend(upstream.get(current, []))

    return visited


def polygons(geometry):
    if geometry.geom_type == "Polygon":
        return [geometry]

    result = []

    if hasattr(geometry, "geoms"):
        for part in geometry.geoms:
            result.extend(polygons(part))

    return result


def area_km2(geometry):
    area, _ = GEOD.geometry_area_perimeter(geometry)
    return abs(area) / 1e6


report = {}

for name, outlet in OUTLETS.items():
    print(f"\nProcessing {name}...")

    if outlet not in attributes:
        print("Outlet missing from search region.")
        continue

    ids = trace_upstream(outlet)

    expected = float(
        attributes[outlet]["UP_AREA"]
    )

    summed = sum(
        float(attributes[i]["SUB_AREA"])
        for i in ids
    )

    trace_difference = (
        abs(summed - expected) / expected * 100
    )

    print("Subdivisions:", len(ids))
    print("Official area:", expected)
    print("Traced area:", round(summed, 2))
    print("Trace difference:", round(trace_difference, 2), "%")

    if trace_difference > 2:
        print("FAILED: Possible missing upstream basins.")
        continue

    selected = basins.filter(
        ee.Filter.inList("HYBAS_ID", list(ids))
    )

    # Retrieve individual polygons before repair.
    feature_data = selected.getInfo()["features"]

    repaired_parts = []

    for feature in feature_data:
        geom = shape(feature["geometry"])
        fixed = make_valid(geom)
        repaired_parts.extend(polygons(fixed))

    dissolved = unary_union(repaired_parts)

    actual = area_km2(dissolved)

    area_difference = (
        abs(actual - expected) / expected * 100
    )

    print("Geometry area:", round(actual, 2))
    print("Geometry difference:", round(area_difference, 2), "%")

    if not dissolved.is_valid or area_difference > 2:
        print("FAILED: Geometry validation.")
        continue

    output = OUTPUT_DIR / f"{name}_candidate.geojson"

    with open(output, "w") as f:
        json.dump({
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "properties": {
                    "basin_name": name,
                    "outlet_id": outlet,
                    "upstream_area_km2": expected,
                    "verification_status": "provisional"
                },
                "geometry": mapping(dissolved)
            }]
        }, f)

    report[name] = {
        "outlet_id": outlet,
        "subdivisions": len(ids),
        "official_area_km2": expected,
        "geometry_area_km2": actual,
        "trace_difference_pct": trace_difference,
        "geometry_difference_pct": area_difference,
        "status": "provisional"
    }

    print("Saved:", output)

report_path = OUTPUT_DIR / "remaining_watershed_report.json"

with open(report_path, "w") as f:
    json.dump(report, f, indent=2)

print("\nCompleted.")
print("Boundaries generated:", len(report))
print("Report:", report_path)
