from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent

# Load results

chicago = pd.read_csv(BASE_DIR / "street_dataset_predictions.csv")
nyc = pd.read_csv(BASE_DIR / "nyc_predictions.csv")


# Count anomalies

chicago_anomalies = (
    chicago["anomaly"] == -1
).sum()

nyc_anomalies = (
    nyc["anomaly"] == -1
).sum()


print("CHICAGO")
print("Total streets:", len(chicago))
print("Anomalies:", chicago_anomalies)
print(
    "Percentage:",
    chicago_anomalies / len(chicago) * 100
)


print()


print("NEW YORK CITY")
print("Total streets:", len(nyc))
print("Anomalies:", nyc_anomalies)
print(
    "Percentage:",
    nyc_anomalies / len(nyc) * 100
)