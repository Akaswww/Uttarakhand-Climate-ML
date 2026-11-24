
import ee
import geemap

ee.Initialize(
    project="uttarakhand-climate-research"
)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

candidates = {
    "Branch_A": {
        "id": 4120760960,
        "color": "red"
    },
    "Branch_B": {
        "id": 4120760950,
        "color": "blue"
    },
    "Downstream": {
        "id": 4120761480,
        "color": "green"
    }
}

m = geemap.Map(
    center=[30.15, 78.60],
    zoom=10
)

for name, info in candidates.items():

    feature = basins.filter(
        ee.Filter.eq(
            "HYBAS_ID",
            info["id"]
        )
    )

    print(name, ":", feature.size().getInfo())

    m.addLayer(
        feature.style(
            color=info["color"],
            fillColor="00000055",
            width=3
        ),
        {},
        name
    )

m.addLayer(
    ee.Geometry.Point([78.598, 30.146]),
    {"color": "yellow"},
    "Devprayag reference"
)

m.save("devprayag_verification.html")

print("Map created successfully!")
