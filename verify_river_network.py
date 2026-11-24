
import ee
import geemap

PROJECT_ID = "uttarakhand-climate-research"

ee.Initialize(project=PROJECT_ID)

# HydroBASINS Level 12
basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# HydroRIVERS river network
rivers = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/FreeFlowingRivers"
)

# Candidate watershed IDs
candidates = {
    "Ganga": 4120764080,
    "Yamuna": 4120751530,
    "Ramganga": 4120779220,
    "Kali_Sharda": 4120786950
}

colors = {
    "Ganga": "red",
    "Yamuna": "blue",
    "Ramganga": "green",
    "Kali_Sharda": "orange"
}

m = geemap.Map(center=[30.0, 79.0], zoom=7)

for name, basin_id in candidates.items():

    basin = basins.filter(
        ee.Filter.eq("HYBAS_ID", basin_id)
    )

    # Show candidate subdivision
    m.addLayer(
        basin.style(
            color=colors[name],
            fillColor="00000033",
            width=3
        ),
        {},
        name + " candidate"
    )

    # Show river segments in and around it
    nearby_rivers = rivers.filterBounds(
        basin.geometry().buffer(10000)
    )

    m.addLayer(
        nearby_rivers.style(
            color="00BFFF",
            width=2
        ),
        {},
        name + " nearby rivers"
    )

m.save("river_network_verification.html")

print("River network map saved successfully!")
