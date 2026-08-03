import pandas as pd
import numpy as np
from shapely import wkt
from shapely.geometry import LineString, MultiLineString
from collections import defaultdict


# ==============================
# LOAD DATA
# ==============================

nyc = pd.read_csv("NYC_street_segment.csv")

print("Rows:", len(nyc))


# ==============================
# GEOMETRY PROCESSING
# ==============================

def get_endpoints(wkt_string):

    geom = wkt.loads(wkt_string)

    if isinstance(geom, MultiLineString):
        coords = list(geom.geoms[0].coords)

        start = coords[0]
        end = list(geom.geoms)[-1].coords[-1]

    elif isinstance(geom, LineString):
        coords = list(geom.coords)

        start = coords[0]
        end = coords[-1]

    return start, end


nyc["endpoints"] = nyc["WKT"].apply(get_endpoints)

nyc["start_node"] = nyc["endpoints"].apply(lambda x: x[0])
nyc["end_node"] = nyc["endpoints"].apply(lambda x: x[1])


# ==============================
# LENGTH
# ==============================

# dataset length is meters
nyc["length_miles"] = (
    nyc["shape_leng"] / 1609.34
)


# ==============================
# CRASH VARIABLE
# ==============================

nyc["crash_count"] = (
    nyc["PEDESTRIANS_INJURED_Maxwidth_1416"].fillna(0)
    +
    nyc["PEDESTRIANS_INJURED_Maxwidth_1719"].fillna(0)
    +
    nyc["PEDESTRIANS_INJURED_Maxwidth_2022"].fillna(0)
)


nyc["crash_density"] = (
    nyc["crash_count"]
    /
    nyc["length_miles"]
)


# ==============================
# GRAPH FEATURES
# ==============================

node_degree = defaultdict(int)

for _, row in nyc.iterrows():

    node_degree[row["start_node"]] += 1
    node_degree[row["end_node"]] += 1


nyc["degree_start"] = (
    nyc["start_node"]
    .map(node_degree)
)

nyc["degree_end"] = (
    nyc["end_node"]
    .map(node_degree)
)


# ==============================
# NEIGHBOR CRASH FEATURE
# ==============================

node_crashes = defaultdict(list)

for _, row in nyc.iterrows():

    node_crashes[row["start_node"]].append(
        row["crash_count"]
    )

    node_crashes[row["end_node"]].append(
        row["crash_count"]
    )


def get_neighbor_average(row):

    neighbors = (
        node_crashes[row["start_node"]]
        +
        node_crashes[row["end_node"]]
    )

    if len(neighbors) > 0:
        return np.mean(neighbors)

    return 0


nyc["neighbor_avg_crashes"] = (
    nyc.apply(
        get_neighbor_average,
        axis=1
    )
)


# ==============================
# SAVE FINAL ML DATASET
# ==============================

nyc[
[
"length_miles",
"crash_count",
"crash_density",
"degree_start",
"degree_end",
"neighbor_avg_crashes"
]
].to_csv(
"nyc_street_dataset_ml.csv",
index=False
)

print("Finished")