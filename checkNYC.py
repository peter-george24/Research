import pandas as pd

df = pd.read_csv("nyc_street_dataset_ml.csv")

print(df.head())

print("\nShape:")
print(df.shape)

print("\nColumns:")
print(df.columns)

print("\nMissing values:")
print(df.isnull().sum())