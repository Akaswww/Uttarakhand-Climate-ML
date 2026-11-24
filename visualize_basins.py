
import ee
import geemap

PROJECT_ID = "uttarakhand-climate-research"

ee.Initialize(project=PROJECT_ID)

basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

points = {
    "Devprayag": [78.598, 30.146],
    "Upper_Yamuna": [78.45, 30.75],
    "Ramganga": [79.10, 29.65],
    "Kali_Sharda": [80.35, 29.55],
}

m = geemap.Map(center=[30.1, 79.2], zoom=7)

colors = {
    "Devprayag": "red",
    "Upper_Yamuna": "blue",
    "Ramganga": "green",
    "Kali_Sharda": "orange",
}

for name, coords in points.items():
    point = ee.Geometry.Point(coords)

    candidate = basins.filterBounds(point)

    m.addLayer(
        candidate.style(
            color=colors[name],
            fillColor="00000033",
            width=2
        ),
        {},
        name + " subdivision"
    )

    m.addLayer(
        ee.FeatureCollection([
            ee.Feature(point, {"name": name})
        ]),
        {"color": colors[name]},
        name + " reference"
    )

m.save("candidate_basins_map.html")

print("Map saved: candidate_basins_map.html")
