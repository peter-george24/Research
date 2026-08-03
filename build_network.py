import networkx as nx

from utils import get_street_dataset


streets = get_street_dataset()


G = nx.Graph()


for _, row in streets.iterrows():

    start = row["FNODE_ID"]
    end = row["TNODE_ID"]

    G.add_edge(
        start,
        end,
        crash_density=row["crash_density"],
        crash_count=row["crash_count"],
        length=row["length_miles"]
    )


print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())