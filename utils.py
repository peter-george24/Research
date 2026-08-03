import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from shapely import wkt


# ==========================================================
# LOAD CRASH DATA
# ==========================================================

def load_crashes(path="crashDataset.csv"):

    print("Loading crash dataset...")

    crashes = pd.read_csv(
        path,
        low_memory=False
    )

    print("Total crash records:", len(crashes))


    # Remove crashes without coordinates

    crashes = crashes.dropna(
        subset=[
            "LATITUDE",
            "LONGITUDE"
        ]
    )


    # Convert coordinates into geometry

    geometry = [
        Point(xy)
        for xy in zip(
            crashes["LONGITUDE"],
            crashes["LATITUDE"]
        )
    ]


    crashes = gpd.GeoDataFrame(
        crashes,
        geometry=geometry,
        crs="EPSG:4326"
    )


    return crashes



# ==========================================================
# LOAD STREET NETWORK
# ==========================================================

def load_streets(path="theStreets.csv"):

    print("Loading street network...")

    streets = pd.read_csv(
        path,
        low_memory=False
    )


    print(
        "Street segments:",
        len(streets)
    )


    # Convert WKT geometry into shapely geometry

    streets["geometry"] = streets["the_geom"].apply(
        wkt.loads
    )


    streets = gpd.GeoDataFrame(
        streets,
        geometry="geometry",
        crs="EPSG:4326"
    )


    return streets



# ==========================================================
# MATCH CRASHES TO STREET SEGMENTS
# ==========================================================

def match_crashes_to_streets(
        crashes,
        streets
):

    print("Matching crashes to streets...")


    # Project to meters

    crashes = crashes.to_crs(
        "EPSG:26916"
    )

    streets = streets.to_crs(
        "EPSG:26916"
    )


    matched = gpd.sjoin_nearest(
        crashes,
        streets,
        distance_col="distance_to_street"
    )


    print(
        "Matched crashes:",
        len(matched)
    )


    return matched



# ==========================================================
# CREATE STREET LEVEL DATASET
# ==========================================================

def create_street_dataset(
        streets,
        matched
):

    print(
        "Creating street-level crash dataset..."
    )

    # Count crashes per street
    crash_counts = (
        matched
        .groupby(
            "OBJECTID"
        )
        .size()
        .reset_index(
            name="crash_count"
        )
    )

    streets = streets.merge(
        crash_counts,
        on="OBJECTID",
        how="left"
    )

    streets["crash_count"] = (
        streets["crash_count"]
        .fillna(0)
    )

    # Project to a metric CRS before measuring length
    streets = streets.to_crs("EPSG:26916")

    # Calculate length in miles
    streets["length_miles"] = (
        streets.geometry.length
        /
        1609.34
    )

    # Remove zero length roads
    streets = streets[
        streets["length_miles"] > 0
    ]

    # Crash density
    streets["crash_density"] = (
        streets["crash_count"]
        /
        streets["length_miles"]
    )

    print(
        "Finished street dataset:",
        len(streets)
    )

    return streets



# ==========================================================
# COMPLETE PIPELINE
# ==========================================================

def get_street_dataset():

    crashes = load_crashes()

    streets = load_streets()

    matched = match_crashes_to_streets(
        crashes,
        streets
    )

    streets = create_street_dataset(
        streets,
        matched
    )


    return streets