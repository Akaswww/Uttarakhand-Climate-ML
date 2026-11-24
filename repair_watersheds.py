
import json
from pathlib import Path

from shapely.geometry import shape, mapping
from shapely.validation import make_valid
from shapely.ops import unary_union
from pyproj import Geod

FOLDER = Path("data/raw/basin_boundaries")
GEOD = Geod(ellps="WGS84")

def area_km2(geometry):
    return abs(
        GEOD.geometry_area_perimeter(geometry)[0]
    ) / 1e6

def collect_polygons(geometry):
    if geometry.geom_type == "Polygon":
        return [geometry]

    if hasattr(geometry, "geoms"):
        result = []
        for part in geometry.geoms:
            result.extend(collect_polygons(part))
        return result

    return []

for name in ["bhagirathi", "alaknanda"]:

    print(f"\n{'=' * 40}")
    print(name.upper())

    path = FOLDER / f"{name}_candidate.geojson"

    with open(path) as file:
        data = json.load(file)

    feature = data["features"][0]
    geometry = shape(feature["geometry"])

    components = collect_polygons(geometry)

    original_area = sum(
        area_km2(p) for p in components
    )

    print("Original components:", len(components))
    print("Original area:", round(original_area, 2))

    # Repair each polygon individually.
    repaired_parts = []

    for component in components:
        fixed = make_valid(component)
        repaired_parts.extend(
            collect_polygons(fixed)
        )

    repaired_sum = sum(
        area_km2(p) for p in repaired_parts
    )

    print("Individually repaired area:",
          round(repaired_sum, 2))

    # Dissolve repaired polygons.
    dissolved = unary_union(repaired_parts)

    final_area = area_km2(dissolved)

    expected = float(
        feature["properties"]["upstream_area_km2"]
    )

    difference = (
        abs(final_area - expected)
        / expected * 100
    )

    print("Dissolved area:", round(final_area, 2))
    print("Expected area:", expected)
    print("Difference:", round(difference, 2), "%")
    print("Geometry valid:", dissolved.is_valid)

    # Do not export questionable boundaries.
    if difference > 2 or not dissolved.is_valid:
        print("FAILED VALIDATION")
        print("Original HydroBASINS polygons must")
        print("be retrieved and checked individually.")
        continue

    feature["geometry"] = mapping(dissolved)

    output = FOLDER / f"{name}_clean.geojson"

    with open(output, "w") as file:
        json.dump({
            "type": "FeatureCollection",
            "features": [feature]
        }, file)

    print("VALIDATION PASSED")
    print("Saved:", output)
