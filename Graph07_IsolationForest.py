import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# -----------------------
# Load dataset
# -----------------------

streets = pd.read_csv("street_dataset_ml.csv")

# -----------------------
# Features for ML
# -----------------------

features = streets[
    [
        "length_miles",
        "crash_count",
        "crash_density",
        "degree_start",
        "degree_end",
        "neighbor_avg_crashes"
    ]
]

# -----------------------
# Scale features
# -----------------------

scaler = StandardScaler()

X = scaler.fit_transform(features)

# -----------------------
# Train Isolation Forest
# -----------------------

model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(X)

# -----------------------
# Predictions
# -----------------------

streets["anomaly"] = model.predict(X)

streets["anomaly_score"] = model.decision_function(X)

# -----------------------
# Top anomalies
# -----------------------

anomalies = streets[
    streets["anomaly"] == -1
].sort_values(
    "anomaly_score"
)

print()

print("Total anomalies:", len(anomalies))

print()

print(
    anomalies[
        [
            "STREET_NAM",
            "crash_count",
            "crash_density",
            "neighbor_avg_crashes",
            "anomaly_score"
        ]
    ].head(20)
)

# -----------------------
# Save
# -----------------------

streets.to_csv(
    "street_dataset_predictions.csv",
    index=False
)

print()

print("Finished!")