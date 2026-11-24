
import ee

ee.Initialize(
    project="uttarakhand-climate-research"
)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# Approximate reference points near river locations.
# These are NOT verified catchment outlets.
points = {
    "Devprayag_reference": (78.598, 30.146),
    "Upper_Yamuna_reference": (78.45, 30.75),
    "Ramganga_reference": (79.10, 29.65),
    "Kali_Sharda_reference": (80.35, 29.55),
}

for name, (lon, lat) in points.items():
    point = ee.Geometry.Point([lon, lat])

    matching = basins.filterBounds(point)

    print(f"\n{name}")
    print("Matching subdivisions:", matching.size().getInfo())

    if matching.size().getInfo() > 0:
        feature = matching.first()

        attributes = feature.toDictionary([
            "HYBAS_ID",
            "NEXT_DOWN",
            "SUB_AREA",
            "UP_AREA",
            "MAIN_BAS"
        ]).getInfo()

        print(attributes)
    else:
        print("No subdivision found at this point.")
