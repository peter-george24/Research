import pandas as pd

streets = pd.read_csv("theStreets.csv", low_memory=False)
print(streets.columns.tolist())