
import ee

ee.Initialize(project="uttarakhand-climate-research")

# HydroBASINS Level 12
basins = ee.FeatureCollection(
    "WWF/HydroSHEDS/v1/Basins/hybas_12"
)

# Approximate Uttarakhand test region
region = ee.Geometry.Rectangle([
    77.5, 28.7, 81.1, 31.5
])

selected = basins.filterBounds(region)

print("HydroBASINS connected successfully!")
print("Number of intersecting subdivisions:")
print(selected.size().getInfo())

print("Example basin attributes:")
print(selected.first().toDictionary().getInfo())
