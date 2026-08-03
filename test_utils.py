import pandas as pd

streets = pd.read_csv("theStreets.csv")

print(streets["the_geom"].head())