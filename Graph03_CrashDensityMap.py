import folium
import branca.colormap as cm

from utils import get_street_dataset


# -------------------------------
# Load dataset
# -------------------------------

streets = get_street_dataset()
# Convert back to latitude/longitude for Folium
streets = streets.to_crs("EPSG:4326")

# Remove zero crash streets

streets = streets[
    streets["crash_density"] > 0
]


# -------------------------------
# Create map
# -------------------------------

center = [
    41.8781,
    -87.6298
]


m = folium.Map(
    location=center,
    zoom_start=11
)


# -------------------------------
# Create color scale
# -------------------------------

minimum = streets["crash_density"].min()

maximum = streets["crash_density"].quantile(0.99)


colormap = cm.LinearColormap(
    colors=[
        "blue",
        "yellow",
        "red"
    ],
    vmin=minimum,
    vmax=maximum
)


colormap.caption = (
    "Crash Density (Crashes per Mile)"
)


m.add_child(colormap)


# -------------------------------
# Add streets
# -------------------------------

for _, row in streets.iterrows():

    density = row["crash_density"]


    folium.GeoJson(
        row.geometry,
        style_function=lambda feature,
        density=density: {
            "color": colormap(density),
            "weight": 3,
            "opacity": 0.8
        }
    ).add_to(m)


# -------------------------------
# Save
# -------------------------------

m.save(
    "figures/Graph03_CrashDensityMap.html"
)


print(
    "Map created!"
)