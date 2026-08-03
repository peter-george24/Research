from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def analyze(file):

    df = pd.read_csv(BASE_DIR / file)

    print("\n====================")
    print(file)
    print("====================")

    normal = df[df["anomaly"] == 1]
    anomaly = df[df["anomaly"] == -1]


    features = [
        "crash_count",
        "crash_density",
        "degree_start",
        "degree_end",
        "neighbor_avg_crashes"
    ]


    results = pd.DataFrame({
        "Normal Roads": normal[features].mean(),
        "Anomalous Roads": anomaly[features].mean()
    })

    print(results)



analyze("street_dataset_predictions.csv")

analyze("nyc_predictions.csv")