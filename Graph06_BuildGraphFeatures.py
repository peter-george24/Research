import networkx as nx
import pandas as pd

from utils import get_street_dataset
streets = get_street_dataset()
G = nx.Graph()

for _, row in streets.iterrows():

    G.add_edge(
        row["FNODE_ID"],
        row["TNODE_ID"],
        objectid=row["OBJECTID"]
    )

print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

degree = dict(G.degree())

streets["degree_start"] = streets["FNODE_ID"].map(degree)

streets["degree_end"] = streets["TNODE_ID"].map(degree)
object_lookup = streets.set_index("OBJECTID")
neighbor_average = []

for _, row in streets.iterrows():

    neighbors = set()

    for node in [row["FNODE_ID"], row["TNODE_ID"]]:

        for u, v, data in G.edges(node, data=True):

            obj = data["objectid"]

            if obj != row["OBJECTID"]:

                neighbors.add(obj)

    if len(neighbors) == 0:

        neighbor_average.append(0)

    else:

        avg = object_lookup.loc[
            list(neighbors),
            "crash_count"
        ].mean()

        neighbor_average.append(avg)

streets["neighbor_avg_crashes"] = neighbor_average
streets.to_csv(
    "street_dataset_ml.csv",
    index=False
)

print("Finished!")

print(streets[
    [
        "crash_count",
        "crash_density",
        "degree_start",
        "degree_end",
        "neighbor_avg_crashes"
    ]
].head())