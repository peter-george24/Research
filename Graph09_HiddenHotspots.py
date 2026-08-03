import pandas as pd


# Load ML results

streets = pd.read_csv(
    "street_dataset_predictions.csv"
)


# Traditional hotspot definition

threshold = streets[
    "crash_density"
].quantile(0.95)


streets["traditional_hotspot"] = (
    streets["crash_density"] >= threshold
)


# Isolation Forest anomalies

streets["ml_hotspot"] = (
    streets["anomaly"] == -1
)


# Find ML-only hotspots

hidden = streets[
    (streets["ml_hotspot"] == True)
    &
    (streets["traditional_hotspot"] == False)
]


print("Potential ML-discovered hotspots:")
print()

print(
    hidden[
        [
            "STREET_NAM",
            "crash_count",
            "crash_density",
            "neighbor_avg_crashes",
            "anomaly_score"
        ]
    ]
    .sort_values(
        "anomaly_score"
    )
    .head(30)
)