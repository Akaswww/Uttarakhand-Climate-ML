
import ee
import geemap

ee.Initialize(project="uttarakhand-climate-research")

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

candidates = {
    "Ganga": {
        "id": 4120764080,
        "point": [78.53, 30.10],
        "color": "red"
    },
    "Yamuna": {
        "id": 4120751530,
        "point": [77.95, 30.45],
        "color": "blue"
    },
    "Ramganga": {
        "id": 4120779220,
        "point": [79.15, 29.45],
        "color": "green"
    },
    "Kali_Sharda": {
        "id": 4120786950,
        "point": [80.35, 29.55],
        "color": "orange"
    }
}

m = geemap.Map(
    center=[30.0, 79.0],
    zoom=7
)

for river, info in candidates.items():

    selected = basins.filter(
        ee.Filter.eq("HYBAS_ID", info["id"])
    )

    m.addLayer(
        selected.style(
            color=info["color"],
            fillColor="00000044",
            width=3
        ),
        {},
        river + " candidate"
    )

    m.addLayer(
        ee.FeatureCollection([
            ee.Feature(
                ee.Geometry.Point(info["point"]),
                {"name": river}
            )
        ]),
        {"color": info["color"]},
        river + " reference point"
    )

m.save("remaining_basins_verification.html")

print("Verification map created successfully!")
